# Deel for Java

Bind the static `deel` connection with `DeelClient.fromProject`. The client resolves the organization token for each GET. It supports contract lookup and lists contracts, contract tasks, amendments, and termination reasons. The typed outputs omit worker details, compensation and attachments. Setup requires a Deel organization token with `contracts:read`. Follow the [connection guide](../README.md).

The Worker registers [JavaDeelGetContract](examples/io/superdurable/dexconnectors/deel/GetContractFlow.java) and [JavaDeelListContracts](examples/io/superdurable/dexconnectors/deel/ListContractsFlow.java). Start the lookup with a `contractId`. Start the listing with an empty object for the first page, or pass the previous `nextCursor` as `afterCursor` and an optional `limit` from 1 through 100. Only the found or listed branch is wired.

From this directory, with a local Dex service running and `DEX_FLOW_SERVICE_ADDRESS` set:

```sh
./gradlew --include-build ../../../sdkjava deelWorker
./gradlew --include-build ../../../sdkjava check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/deel/ListContractsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/deel-java-list
```

The FDG analyzer validates both examples and reports warnings for the external SDK Query Step and its completion edge. The Worker integration tests exercise both Steps with a retry.
