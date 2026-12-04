# FXiaoke CRM object metadata for Java

The Worker uses the project connection named `fxiaoke`. Start the Flow with an empty JSON object to list the object definitions visible to the configured employee. Each result contains the API name, localized display name, and active flag in provider order. [Flow](examples/io/superdurable/dexconnectors/fxiaoke/ListObjectMetadataFlow.java) · [Worker](examples/io/superdurable/dexconnectors/fxiaoke/FXiaokeWorker.java)

Select the OpenAPI cloud host for your organization and configure its employee ID, app ID, app secret and permanent code in Dex Web. The Worker acquires a short-lived access token and renews it after expiry or a credential change. [Connection setup](../README.md)

Run these commands from this package. The Worker integration test requires a running Dex server and serves provider responses locally.

```sh
./gradlew --include-build ../../../sdkjava build
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 ./gradlew --include-build ../../../sdkjava dexDevTest
./gradlew --include-build ../../../sdkjava fXiaokeWorker
dexcli visualize examples/io/superdurable/dexconnectors/fxiaoke/ListObjectMetadataFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/fxiaoke-java --open=false
```

The Java graph analyzer reports the external Query Step as unresolved and the result Step as unreachable. The Worker test executes the transition after token renewal and retry.
