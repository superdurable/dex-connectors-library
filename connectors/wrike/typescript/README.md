# Wrike TypeScript connector

This package lists, reads, creates, updates, and deletes Wrike tasks. Task results contain the ID, title, and status. Go-recorded conformance verifies provider requests, branches, retries, and creation checkpoints.

Create a Permanent Access Token under **profile > Apps & Integrations > API** and save it as `api_token` in Dex Web Connections. Leave `baseUrl` blank for the US host or set `https://app-eu.wrike.com/api/v4` for an EU account. See the [connection guide](../README.md) and [runnable example](examples/task-inspection/README.md). Live provider authorization remains unverified.

Use `newListTasksStep`, `newCreateTaskStep`, `newUpdateTaskStep`, and
`newDeleteTaskStep` for typed Steps. Custom `newConnectionWithOperations`
bindings implement all five operations. The package mock provides scripted
defaults.
