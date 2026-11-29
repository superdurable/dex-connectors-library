# Pgyer TypeScript connector

Read provider data through `listUploadedApps` with a Dex Query Step. See [`examples/basic`](examples/basic) for a runnable Worker and Client. Configure the static `pgyer` connection in Dex Web Connections. Conformance replays the Go provider scenarios. Live provider authorization remains unverified.

An omitted or null build version or creation time returns an empty string. Pgyer HTTP 400 and 404 responses select `providerRejected` with the `VALIDATION` failure kind. A trusted HTTPS proxy may include a path prefix in `baseUrl`.
