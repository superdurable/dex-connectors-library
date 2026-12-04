# AWeber connector

The Go, [Python](python/README.md), and [TypeScript](typescript/README.md) connectors implement `listAccounts` to discover the account authorized through [AWeber OAuth 2.0](https://api.aweber.com/). The [runnable Go account Flow](go/examples/accounts/README.md) uses the static `aweber` Dex Web connection; each language package has its own runnable Flow. Subscriber reads, writes, and webhooks remain in the backlog.

In [AWeber Developer](https://labs.aweber.com/apps), create a confidential integration, register the exact Dex Web redirect URL, and request `account.read`. Copy its Client ID and Client Secret into Dex Web, then authorize the customer account. The connector refreshes tokens through AWeber's token endpoint. It sends only Bearer tokens to the [accounts endpoint](https://api.aweber.com/); token contents never enter Flow inputs or results.

`listAccounts` accepts an optional zero-based offset and page size from 1 to 100; an omitted or zero offset starts at the first account, and an omitted or zero page size uses AWeber's 100-account default. It returns account IDs, company names, the requested offset and size, and the provider's total. AWeber documents a 120-request-per-minute customer limit and returns a `Rate Limit Error` in HTTP 403 for it. The connector retries that response, HTTP 429, request timeouts, and server errors. Live AWeber authorization, provider behavior, and Dex Web rendering have not been verified in this checkout.

## Java and Rust Workers

Both Workers bind the static `aweber` connection. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service. Start the [Java Worker](java/examples/io/superdurable/dexconnectors/aweber/AccountDirectoryWorker.java) with `./gradlew accountDirectoryWorker` from `java/`, or the [Rust Worker](rust/examples/list_accounts.rs) with `cargo run --example list_accounts` from `rust/`. Start `JavaAWeberAccountDirectory` or `RustAWeberAccountDirectory` with `{"offset":2,"limit":3}` to request three accounts after the first two.

The Java example loads the hosted project's pinned configuration with the Worker's AWS region and credential chain. The Rust example also accepts a local Dex Web connections file through `DEX_CONNECTOR_CONFIG_FILE`. Each operation resolves credentials on demand. The Workers renew an expired or undated access token and persist the replacement before issuing the account request. A response that echoes the access token, including inside an escaped JSON string, selects the authentication defect branch.

Generate and lint the Flow Definition Graphs from this connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/aweber/AccountDirectoryWorker.java --language java --schema-version 2.0 --lint app --open=false
dexcli visualize rust/examples/list_accounts.rs --language rust --schema-version 2.0 --lint app --open=false
```
