# SFExpress TypeScript connector

Read standard route event times and codes through `queryRoutes` with a Dex Query Step. See [`examples/basic`](examples/basic) for a runnable Worker and Client. Configure the static `sfexpress` connection in Dex Web Connections. Conformance replays the Go provider scenarios. Live provider authorization remains unverified.

On the `providerRejected` branch, HTTP 401 reports `AUTHENTICATION`, 403 reports `AUTHORIZATION`, and 400, 404 and 412 report `VALIDATION`.
