# FreshBooks connector for Java

The [Worker](examples/io/superdurable/dexconnectors/freshbooks/FreshBooksWorker.java) binds the project's `freshbooks` connection with `FreshBooksClient.fromProject`. Its two Flows use the operation-specific factories on `FreshBooksInvoices`. The [single-invoice Flow](examples/io/superdurable/dexconnectors/freshbooks/GetInvoiceFlow.java) returns an invoice. The [list Flow](examples/io/superdurable/dexconnectors/freshbooks/ListInvoicesFlow.java) returns a page in provider order. Amounts retain their decimal text.

Configure the accounting account, OAuth scopes and HTTPS redirect URI using the [connector guide](../README.md). The project credential provider resolves credentials at execution time and stores rotated tokens. Refresh requests include the configured redirect URI.

From this directory, run `./gradlew --include-build ../../../sdkjava build`. For Worker integration tests, start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the service address, and run `./gradlew --include-build ../../../sdkjava dexDevTest`. With a configured project, run `./gradlew --include-build ../../../sdkjava freshBooksWorker` to serve both Flows.
