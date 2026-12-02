# OneSpan Sign TypeScript connector

This package implements all twelve package and signer operations for Dex TypeScript Flows. Queries project package metadata and signer role IDs. Go-recorded conformance verifies exact requests, branches, bounded retries, and outputs.

The listing models use `SignedInteger` and the examples apply `exactIntegerJSONCodec` for page positions and totals outside the JavaScript safe integer range.

Reveal the account API Key under **Admin > API Access > Authentication Settings > API Key and Client Apps > API Key > View** and save it in the Dex Web connection's secret `api_key` field. The connector sends it in the `Authorization: Basic` header. Leave `baseUrl` blank for Sandbox; select the account's `/api` root for Production. See the [connection guide](../README.md) and [runnable example](examples/package-inspection/README.md). Live provider authorization remains unverified.
