# Braintree Python transaction lookup

This runnable Flow reads one Braintree transaction with `getTransaction` through the static `braintree` connection and persists its profile. Configure `publicKey` and secret `privateKey` in Dex Web Connections using the [connection guide](../../../README.md). Optional branches are unwired and fail the Flow when selected.

From `connectors/braintree/python`, run `uv run python -m examples.transaction_read.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `BraintreeTransactionReadPython` with a unique Flow ID and input `{"transactionId":"txn-1"}`. Replace the sample IDs with GraphQL transaction ID from your Braintree account.

The same Worker registers [typed read Flows](operations.py) for all other Queries.
Use the corresponding GraphQL resource ID for each lookup. For search
pagination, pass the returned `endCursor` as `after` when `hasNextPage` is true.

The Worker also registers [write Flows](write_flows.py) for charge, capture, void,
refund, customer updates, and deletions. The four payment mutations reuse
Braintree’s `apiRequestKey` for each retry of a Dex call. The local integration
suite uses recorded responses for all eight write Flows and checks stable keys
after provider 500 responses.
