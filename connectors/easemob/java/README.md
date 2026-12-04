# Easemob user lookup for Java

Start the Worker with the project connection named `easemob`. Pass the registered IM user ID in `userId`. The Flow returns the matching account’s ID, UUID, creation and modification timestamps in Unix milliseconds, activation status, and push nickname. [Flow](examples/io/superdurable/dexconnectors/easemob/GetUserDetailFlow.java) · [Worker](examples/io/superdurable/dexconnectors/easemob/EasemobWorker.java)

Use the REST host and credentials for the same Easemob application. The Worker reuses the App Token until shortly before expiry and refreshes it once if the user endpoint returns HTTP 401. [Connection setup](../README.md)

From this directory, run the following commands. The Worker test requires a running Dex server and uses a local HTTP provider.

```sh
./gradlew --include-build ../../../sdkjava build
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 ./gradlew --include-build ../../../sdkjava dexDevTest
./gradlew --include-build ../../../sdkjava easemobWorker
dexcli visualize examples/io/superdurable/dexconnectors/easemob/GetUserDetailFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/easemob-java --open=false
```

The Java graph analyzer reports the external Query Step as unresolved and the result Step as unreachable. The Worker test executes that transition after a retry.
