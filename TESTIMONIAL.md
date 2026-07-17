# TESTIMONIAL

## Overall Approach
I first focused on getting the full stack into a verifiable running state, then traced the frontend errors back to the API configuration and backend diagnostics. After the setup issues were resolved, I implemented the missing station list and shortest-route functionality using the existing SQLite graph schema.

## Understanding the Project
The application uses FastAPI for backend APIs, PostgreSQL for operational data such as system configuration, tickets, and worker heartbeat, and SQLite for static metro network metadata. The frontend is a Vite React app that consumes the backend endpoints for diagnostics, route planning, station selection, and ticket booking.

## Bugs Encountered During Setup
The frontend API client was pointing to port 8080 while the backend runs on port 8000. The FastAPI CORS configuration did not include the Vite dev origin. The SQLite helper pointed to an invalid database path and filename, which caused the SQLite vault key check to fail. The station list endpoint and route engine were also intentionally incomplete.

## Resolutions
I updated the frontend API base URL to use the running backend port, allowed the Vite dev origin in CORS, fixed the SQLite database path, implemented `/allstations`, and added Dijkstra-based shortest path calculation over the `stations`, `connections`, and `interchanges` tables. I also restored a corrected backend `.env.example` file.

## Challenges Faced
The main challenge was separating configuration failures from missing implementation. The diagnostic UI showed multiple failures, but the root causes were a mix of API port mismatch, SQLite path resolution, and intentionally empty backend functions.

## Assumptions Made
When multiple station records share the same name across different lines, the route calculation considers all matching source and destination nodes and returns the fastest path among them. Interchange edges add transfer time but no fare.

## Future Improvements
With more time, I would add automated backend tests for the route engine, improve fare rules if a more realistic fare model is required, and add clearer environment validation on startup so setup issues are surfaced immediately.
