# Dropbox Sign Python connector

Version 0.2.0 implements all 10 Dropbox Sign operations for Dex Python Flows. These operations read, send, remind, cancel, and update signature requests and list, read, and delete templates. The [connector guide](../README.md) describes request inputs, retry limits, and reconciliation.

When upgrading a custom `new_connection_with_operations` binding to 0.2.0, supply the nine added operation handlers. The client-backed and project constructors bind them automatically.

Create or reveal an API key under [Dropbox Sign API Settings](https://app.hellosign.com/home/settings/api) > **API Keys** and save it in Dex Web's secret `api_key` field. The connector sends it as the HTTP Basic username with an empty password. Leave `baseUrl` blank for the public API endpoint. See the [connector README](../README.md) and [runnable example](examples/signature_request_inspection/README.md). Live provider authorization remains unverified.

Run `uv run pytest` to replay exact Go-recorded requests and outcomes. Set
`DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run
`uv run pytest examples/signature_request_inspection/integration_test.py` to exercise the example Flows with a Dropbox Sign fixture.
