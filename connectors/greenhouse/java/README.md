# Greenhouse connector for Java

The [Worker](examples/io/superdurable/dexconnectors/greenhouse/GreenhouseWorker.java) binds the project's `greenhouse` connection using `GreenhouseClient.fromProject` and registers both Flows. The [lookup](examples/io/superdurable/dexconnectors/greenhouse/GetCandidateFlow.java) takes a positive 64-bit candidate ID. The [list Flow](examples/io/superdurable/dexconnectors/greenhouse/ListCandidatesFlow.java) takes a page size or the opaque cursor from a previous page. Both use the operation-specific factories on `GreenhouseCandidates`.

Follow the [connector guide](../README.md) to configure Harvest v3 client credentials. The project provider obtains and stores short-lived access tokens. An expired credential can be renewed following HTTP 401, then the connector repeats the read once with the replacement.

From this directory, build the package and start a Worker with a configured Dex project. For integration tests, start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to the service address.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
./gradlew --include-build ../../../sdkjava greenhouseWorker
```

Generate and lint the two FDG 2.0 definitions from this directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/greenhouse/GetCandidateFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/greenhouse-java-get --open=false
dexcli visualize examples/io/superdurable/dexconnectors/greenhouse/ListCandidatesFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/greenhouse-java-list --open=false
```
