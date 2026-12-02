# Productboard Python connector

Version 0.3.0 implements all 11 Productboard operations for Dex Python Flows. These operations list and read feature and note metadata, create and rename features and notes, archive notes, and delete features and notes. The [connector guide](../README.md) describes request inputs, retry limits, and reconciliation.

When upgrading a custom `new_connection_with_operations` binding to 0.3.0, supply the ten added operation handlers. The client-backed and project constructors bind them automatically.

Create a Personal Access Token in [Productboard Workspace Settings > Integrations > Public APIs > Access Token](https://developer.productboard.com/reference/api-token) and enter it in Dex Web secret `api_token`. Leave `baseUrl` blank for the public API endpoint. See the [connector README](../README.md) and [runnable example](examples/feature_discovery/README.md). Real Productboard authorization remains unverified.

Run `uv run pytest` to replay exact Go-recorded requests and outcomes. Set
`DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run
`uv run pytest examples/feature_discovery/integration_test.py` to exercise the example Flows with a Productboard fixture.
