import heapq
from collections import defaultdict
from app.db.sqlite_client import get_sqlite_conn


def get_metro_route(source_name: str, destination_name: str):
    """
    Computes the shortest route (based on travel time) between the source and
    destination metro stations using Dijkstra's algorithm.
    Reads station, connection, and interchange graphs dynamically from SQLite.
    """
    source_name = source_name.strip()
    destination_name = destination_name.strip()

    if not source_name or not destination_name:
        raise ValueError("Source and destination stations are required.")
    if source_name.casefold() == destination_name.casefold():
        raise ValueError("Source and destination stations cannot be the same.")

    with get_sqlite_conn() as conn:
        stations = {
            row["id"]: {"id": row["id"], "name": row["name"], "line": row["line"]}
            for row in conn.execute("SELECT id, name, line FROM stations")
        }

        source_ids = [
            station_id for station_id, station in stations.items()
            if station["name"].casefold() == source_name.casefold()
        ]
        destination_ids = {
            station_id for station_id, station in stations.items()
            if station["name"].casefold() == destination_name.casefold()
        }

        if not source_ids:
            raise ValueError(f"Source station not found: {source_name}")
        if not destination_ids:
            raise ValueError(f"Destination station not found: {destination_name}")

        graph = defaultdict(list)

        for row in conn.execute(
            """
            SELECT station_a_id, station_b_id, travel_time_minutes, fare_inr
            FROM connections
            """
        ):
            graph[row["station_a_id"]].append({
                "to": row["station_b_id"],
                "time": row["travel_time_minutes"],
                "fare": row["fare_inr"],
                "type": "train",
            })

        for row in conn.execute(
            """
            SELECT station_from_id, station_to_id, transfer_time_minutes
            FROM interchanges
            """
        ):
            graph[row["station_from_id"]].append({
                "to": row["station_to_id"],
                "time": row["transfer_time_minutes"],
                "fare": 0,
                "type": "interchange",
            })

    distances = {}
    previous = {}
    queue = []

    for station_id in source_ids:
        distances[station_id] = 0
        heapq.heappush(queue, (0, station_id))

    destination_id = None
    while queue:
        current_time, current_id = heapq.heappop(queue)
        if current_time != distances.get(current_id):
            continue

        if current_id in destination_ids:
            destination_id = current_id
            break

        for edge in graph[current_id]:
            next_id = edge["to"]
            next_time = current_time + edge["time"]
            if next_time < distances.get(next_id, float("inf")):
                distances[next_id] = next_time
                previous[next_id] = (current_id, edge)
                heapq.heappush(queue, (next_time, next_id))

    if destination_id is None:
        raise ValueError(f"No route found between {source_name} and {destination_name}.")

    path_ids = []
    edge_path = []
    cursor = destination_id
    while cursor in previous:
        path_ids.append(cursor)
        prev_id, edge = previous[cursor]
        edge_path.append(edge)
        cursor = prev_id
    path_ids.append(cursor)
    path_ids.reverse()
    edge_path.reverse()

    total_fare = sum(edge["fare"] for edge in edge_path)
    interchange_count = sum(1 for edge in edge_path if edge["type"] == "interchange")

    ordered_itinerary = []
    for idx, station_id in enumerate(path_ids):
        station = stations[station_id]
        next_edge = edge_path[idx] if idx < len(edge_path) else None
        next_station = stations[next_edge["to"]] if next_edge else None

        ordered_itinerary.append({
            "station_id": station["id"],
            "station_name": station["name"],
            "line": station["line"],
            "is_interchange": bool(next_edge and next_edge["type"] == "interchange"),
            "transfer_to": next_station["line"] if next_edge and next_edge["type"] == "interchange" else None,
        })

    return {
        "route_summary": {
            "source": stations[path_ids[0]]["name"],
            "destination": stations[path_ids[-1]]["name"],
            "total_travel_time_minutes": distances[destination_id],
            "total_fare_inr": total_fare,
            "interchanges_count": interchange_count,
        },
        "ordered_itinerary": ordered_itinerary,
    }
