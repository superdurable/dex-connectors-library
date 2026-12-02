# TikTok for Business TypeScript connector

Version 0.2.0 supports all 12 TikTok Marketing API operations in this connector. It can list, create, update, and set the status of campaigns, ad groups, and ads. The package replays Go-recorded requests, outcomes, and retry decisions. [Connector operations and authorization](../README.md)

Custom connections using `newConnectionWithOperations` must bind the 11 added handlers. Create operations allow three possibly effective sends by default and select `uncertain` if TikTok never confirms a resource ID. Status changes accept `ENABLE`, `DISABLE`, and `DELETE`.

The example Worker uses the static `tiktok-business` connection. Local integration covers all 11 new Flows, including HTTP 503 and body-code rate limit recovery. Live TikTok authorization and provider calls remain unverified. [Runnable Flows](examples/campaign-discovery/README.md)
