# FOFA for Java

Configure the connection named `fofa` with the [FOFA authorization guide](../README.md#connection).
The Worker loads a versioned hosted project snapshot and its credential store
through the Java SDK's `DEX_PROJECT_*` environment contract. Set
`DEX_FLOW_SERVICE_ADDRESS` to the Dex gRPC address. The Java SDK supports hosted
project storage and a loopback fixture store through the storage endpoint opt-in.

Start Dex with `dexcli dev -open=false`, run `./gradlew fofaWorker` from this directory,
and start `JavaFofaDomainAssets` with `{"domain":"example.com"}`. The output contains
the first page of matching assets and the total count.

Generate the [example Flow](examples/io/superdurable/dexconnectors/fofa/SearchDomainAssetsFlow.java) definition with
`dexcli visualize examples/io/superdurable/dexconnectors/fofa/SearchDomainAssetsFlow.java --language java --flow JavaFofaDomainAssets --schema-version 2.0 --lint app --open=false --json --out /tmp/fofa-java`.

Run `./gradlew test dexDevTest` with a local Dex server running. The conformance
test replays the Go recordings. The Worker test sends a synthetic 503 from a
loopback provider, then verifies Dex retries and returns the recorded output.
