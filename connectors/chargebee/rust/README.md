# Chargebee connector for Rust

Configure the [Chargebee connection](../README.md#connect) under the name `chargebee`. The Worker uses the configured site’s API base URL and resolves its Read-Only API key on every attempt. The default timeout is 15 seconds and the default response limit is 1 MiB.

| Flow | Input | Result |
| --- | --- | --- |
| [`getSubscription`](examples/get_subscription.rs) | Subscription ID | `SubscriptionStatus` |
| [`listSubscriptions`](examples/list_subscriptions.rs) | Optional limit and offset | `SubscriptionPage` |
| [`getCustomer`](examples/get_customer.rs) | Customer ID | `CustomerIdentity` |
| [`listCustomers`](examples/list_customers.rs) | Optional limit and offset | `CustomerPage` |
| [`getInvoice`](examples/get_invoice.rs) | Invoice ID | `InvoiceStatus` |
| [`listInvoices`](examples/list_invoices.rs) | Optional limit and offset | `InvoicePage` |
| [`getEvent`](examples/get_event.rs) | Event ID | `EventSummary` |
| [`listEvents`](examples/list_events.rs) | Optional limit and offset | `EventPage` |

The examples return one record or one page. A blank offset starts at the first page. To continue, pass the returned `nextOffset` to the same list operation. Invoice totals use the currency’s minor unit. Both totals and Unix event timestamps retain signed 64-bit precision.

## Run locally

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. Run these commands from this directory. The tests replay Go fixtures and exercise a 503 retry on a local HTTP provider through real Dex Workers.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With the named connection available in the project, start the subscription inspection Worker.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_subscription
```

Generate and lint the FDG 2.0 graph for each example.

```sh
dexcli visualize examples/get_subscription.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-rust-get_subscription
dexcli visualize examples/list_subscriptions.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-rust-list_subscriptions
dexcli visualize examples/get_customer.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-rust-get_customer
dexcli visualize examples/list_customers.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-rust-list_customers
dexcli visualize examples/get_invoice.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-rust-get_invoice
dexcli visualize examples/list_invoices.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-rust-list_invoices
dexcli visualize examples/get_event.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-rust-get_event
dexcli visualize examples/list_events.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-rust-list_events
```

The single-file analyzer cannot resolve the external Query Step and emits a graph with no transition edges. The Worker tests exercise the transition to the return Step for each operation.
