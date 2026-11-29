# Chargebee connector for Java

Configure the [Chargebee connection](../README.md#connect) under the name `chargebee`. The Worker uses the configured site’s API base URL and resolves its Read-Only API key on every attempt. The default timeout is 15 seconds and the default response limit is 1 MiB.

| Flow | Input | Result |
| --- | --- | --- |
| [`getSubscription`](examples/io/superdurable/dexconnectors/chargebee/GetSubscriptionFlow.java) | Subscription ID | `SubscriptionStatus` |
| [`listSubscriptions`](examples/io/superdurable/dexconnectors/chargebee/ListSubscriptionsFlow.java) | Optional limit and offset | `SubscriptionPage` |
| [`getCustomer`](examples/io/superdurable/dexconnectors/chargebee/GetCustomerFlow.java) | Customer ID | `CustomerIdentity` |
| [`listCustomers`](examples/io/superdurable/dexconnectors/chargebee/ListCustomersFlow.java) | Optional limit and offset | `CustomerPage` |
| [`getInvoice`](examples/io/superdurable/dexconnectors/chargebee/GetInvoiceFlow.java) | Invoice ID | `InvoiceStatus` |
| [`listInvoices`](examples/io/superdurable/dexconnectors/chargebee/ListInvoicesFlow.java) | Optional limit and offset | `InvoicePage` |
| [`getEvent`](examples/io/superdurable/dexconnectors/chargebee/GetEventFlow.java) | Event ID | `EventSummary` |
| [`listEvents`](examples/io/superdurable/dexconnectors/chargebee/ListEventsFlow.java) | Optional limit and offset | `EventPage` |

The examples return one record or one page. A blank offset starts at the first page. To continue, pass the returned `nextOffset` to the same list operation. Invoice totals use the currency’s minor unit. Both totals and Unix event timestamps retain signed 64-bit precision.

## Run locally

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. Run these commands from this directory. The tests replay Go fixtures and exercise a 503 retry on a local HTTP provider through real Dex Workers.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the named connection available in the project, start the Worker that registers all eight Flows.

```sh
./gradlew --include-build ../../../sdkjava chargebeeWorker
```

Generate and lint the FDG 2.0 graph for each example.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/chargebee/GetSubscriptionFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-java-get_subscription
dexcli visualize examples/io/superdurable/dexconnectors/chargebee/ListSubscriptionsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-java-list_subscriptions
dexcli visualize examples/io/superdurable/dexconnectors/chargebee/GetCustomerFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-java-get_customer
dexcli visualize examples/io/superdurable/dexconnectors/chargebee/ListCustomersFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-java-list_customers
dexcli visualize examples/io/superdurable/dexconnectors/chargebee/GetInvoiceFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-java-get_invoice
dexcli visualize examples/io/superdurable/dexconnectors/chargebee/ListInvoicesFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-java-list_invoices
dexcli visualize examples/io/superdurable/dexconnectors/chargebee/GetEventFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-java-get_event
dexcli visualize examples/io/superdurable/dexconnectors/chargebee/ListEventsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/cbn-java-list_events
```

The single-file analyzer cannot resolve the external Query Step and emits a graph with no transition edges. The Worker tests exercise the transition to the return Step for each operation.
