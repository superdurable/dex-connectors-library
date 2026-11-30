# Plaid connector for Rust

The `getAccounts` Query accepts a non-secret `itemId` and returns account IDs, types, and subtypes. The `getItem` Query accepts an empty object and returns the connected Item’s ID, institution ID when available, and products. The `removeItem` Mutation accepts an empty object and disconnects that Item, invalidating its access token. Run the removal Flow only for explicit offboarding.

Configure the static `plaid` connection with the [Plaid connection guide](../README.md). Credentials are resolved on every provider request. A confirmed prior removal selects `removed`. An incomplete confirmation retries under the Step policy.

## Run the examples

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file saved by Dex Web. From this directory, run the tests and start the Worker for the chosen operation.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_accounts
```

The example names are `get_accounts`, `get_item`, and `remove_item`. Start `RustPlaidGetAccounts` with `{"itemId":"item_123456"}`, replacing the sample ID with the one returned by Plaid Link. Start `RustPlaidGetItem` or `RustPlaidRemoveItem` with `{}`.

Generate the FDG 2.0 graphs from the same directory.

```sh
dexcli visualize examples/get_accounts.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/plaid-rust-get_accounts
dexcli visualize examples/get_item.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/plaid-rust-get_item
dexcli visualize examples/remove_item.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/plaid-rust-remove_item
```

The Dex CLI reports unresolved SDK Step types in these graphs. To show all three operation bindings in Dex Web Connections, load the graphs from the [TypeScript examples](../typescript/examples/accounts-inspection/README.md).
