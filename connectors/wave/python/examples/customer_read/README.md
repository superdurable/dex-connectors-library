# Wave Python customer, product, and invoice Flows

The Worker registers all 17 Wave Flows through the static `wave` connection. The customer lookup Flow persists the profile, and the other Flows return their operation outputs. Configure secret `accessToken` in Dex Web Connections using the [connection guide](../../../README.md). Optional branches are unwired and fail the Flow when selected.

From `connectors/wave/python`, run `uv run python -m examples.customer_read.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `WaveCustomerReadPython` with a unique Flow ID and input `{"businessId":"business-1","customerId":"customer-1"}`. Replace the sample IDs with IDs from your Wave business.

Start `WaveListCustomersPython` with `{"businessId":"business-1","page":1,"pageSize":20}` to list customers. The [operation Flows](operations.py) show the remaining Flow types and input models.
