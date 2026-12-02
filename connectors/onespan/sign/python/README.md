# OneSpan Sign Python connector

This package implements all twelve package and signer operations for Dex Python Flows. Queries project package metadata and signer role IDs. Go-recorded conformance verifies exact requests, branches, bounded retries, and outputs.

Reveal the account API Key under **Admin > API Access > Authentication Settings > API Key and Client Apps > API Key > View** and save it in the Dex Web connection's secret `api_key` field. The connector sends it in the `Authorization: Basic` header. Leave `baseUrl` blank for Sandbox; select the account's `/api` root for Production. See the [connection guide](../README.md) and [runnable example](examples/package_inspection/README.md). Live provider authorization remains unverified.
