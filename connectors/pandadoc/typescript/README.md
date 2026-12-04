# PandaDoc TypeScript connector

This package implements all six PandaDoc document operations for Dex TypeScript Flows. Inspection returns the document ID, name, and status. Go-recorded conformance scenarios verify exact requests, branches, retries, and outputs.

Create or reveal an API key under [PandaDoc Dev Center Configuration](https://app.pandadoc.com/a/#/api-dashboard/configuration) and save it in Dex Web's secret `api_key` field. The connector sends it in the `Authorization: API-Key` header. Leave `baseUrl` blank for global accounts; set it to `https://api.pandadoc.eu/public/v1` for European accounts. See the [connector README](../README.md) and [runnable example](examples/document-inspection/README.md). Live provider authorization remains unverified.

Version 0.2.0 uses Connector SDK 0.13.0 for durable dispatch checkpoints. Custom bindings must supply all six operations. Applications using the built-in client get these bindings automatically.
