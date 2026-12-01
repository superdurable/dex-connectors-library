# Twilio Segment Python connector

This package implements `getSource`, `listSources`, `createSource`, `updateSource`,
and `deleteSource`. Source profiles return the ID, slug, and display name.
Go-recorded conformance verifies requests, outcomes, and create checkpoints.

Create a Workspace Public API token with the Source permissions needed by your Flows in [Segment](https://app.segment.com) under **Settings > Access Management > Tokens > Create Token**. Enter the complete secret as `api_key` in Dex Web Connections. Blank `baseUrl` uses the US endpoint; use `https://eu1.api.segmentapis.com` for EU Workspaces. See the [connection guide](../README.md) and [runnable example](examples/source_inspection/README.md). Live provider authorization remains unverified.

Use `new_list_sources_step`, `new_create_source_step`, `new_update_source_step`,
and `new_delete_source_step` for typed Steps. Custom
`new_connection_with_operations` bindings take all five operations as
keyword arguments. `segmentmock.Mock` provides scripted defaults.
