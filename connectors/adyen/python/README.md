# Adyen Python connector

Version 0.2.0 implements all 10 Adyen checkout operations for Dex Python
Flows, including payment link lifecycle, method discovery, six-digit BIN
lookup, and payment modifications. A modification returns Adyen's receipt for
asynchronous processing. See the [connector guide](../README.md) for how to
confirm the final outcome.

Applications with custom `new_connection_with_operations` bindings must provide the nine
new operation handlers in v0.2.0. The client-backed and project constructors
bind them automatically.

Create a secret API key in Adyen Customer Area > Developers > API credentials and grant the Checkout webservice role. Save it as `api_key` in Dex Web Connections. See the [connection guide](../README.md) and [runnable example](examples/payment_link_inspection/README.md). Live provider authorization remains unverified.

Run `uv run pytest` to replay Go-recorded requests, responses, and retry
decisions. Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run
`uv run pytest examples/payment_link_inspection/integration_test.py` to exercise the Flows against an Adyen fixture.
