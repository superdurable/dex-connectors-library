# Twilio Segment TypeScript connector

This package implements `getSource`, `listSources`, `createSource`, `updateSource`,
and `deleteSource`. Source profiles return the ID, slug, and display name.
Go-recorded conformance verifies requests, outcomes, and create checkpoints.

Create a Workspace Public API token with the Source permissions needed by your Flows in [Segment](https://app.segment.com) under **Settings > Access Management > Tokens > Create Token**. Enter the complete secret as `api_key` in Dex Web Connections. Blank `baseUrl` uses the US endpoint; use `https://eu1.api.segmentapis.com` for EU Workspaces. See the [connection guide](../README.md) and [runnable example](examples/source-inspection/README.md). Live provider authorization remains unverified.

Use `newListSourcesStep`, `newCreateSourceStep`, `newUpdateSourceStep`,
and `newDeleteSourceStep` for typed Steps. Custom
`newConnectionWithOperations` bindings implement all five operations. The
package mock provides scripted defaults.
