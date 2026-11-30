# Plaid connector for Java

The `getAccounts` Query accepts a non-secret `itemId` and returns account IDs, types, and subtypes. The `getItem` Query accepts an empty object and returns the connected Item’s ID, institution ID when available, and products. The `removeItem` Mutation accepts an empty object and disconnects that Item, invalidating its access token. Run the removal Flow only for explicit offboarding.

Configure the static `plaid` connection with the [Plaid connection guide](../README.md). Credentials are resolved on every provider request. A confirmed prior removal selects `removed`. An incomplete confirmation retries under the Step policy.

## Run the examples

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. Configure the hosted project environment described in the [Java SDK guide](../../../sdkjava/README.md). From this directory, run the tests and start the Worker.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
./gradlew --include-build ../../../sdkjava plaidWorker
```

Start `JavaPlaidGetAccounts` with `{"itemId":"item_123456"}`, replacing the example ID with the one returned by Plaid Link. Start `JavaPlaidGetItem` or `JavaPlaidRemoveItem` with `{}`. Each Flow registers only its own operation.

Generate the FDG 2.0 graphs from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/plaid/GetAccountsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/plaid-java-get_accounts
dexcli visualize examples/io/superdurable/dexconnectors/plaid/GetItemFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/plaid-java-get_item
dexcli visualize examples/io/superdurable/dexconnectors/plaid/RemoveItemFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/plaid-java-remove_item
```

The Dex CLI reports unresolved SDK Step types in these graphs. To show all three operation bindings in Dex Web Connections, load the graphs from the [TypeScript examples](../typescript/examples/accounts-inspection/README.md).
