# Youzan for Java

`YouzanClient.fromProject` binds the named Youzan connection and resolves its shop access token for each attempt. The `found` branch returns the authorized shop ID, name, role, business line, and any logo or homepage URL. See the [connector guide](../README.md) for Youzan Cloud permissions and token setup.

Start the [shop details Flow](examples/io/superdurable/dexconnectors/youzan/GetShopBasicFlow.java) with an empty JSON object (`{}`). The example uses the static `youzan` connection. Run these commands from this directory with Dex running and `DEX_FLOW_SERVICE_ADDRESS` set.

```sh
./gradlew --include-build ../../../sdkjava youzanWorker
./gradlew --include-build ../../../sdkjava check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/youzan/GetShopBasicFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/youzan-java-fdg
```

The FDG analyzer cannot derive a form for the empty start input or resolve the SDK Query Step and its completion edge. The Worker integration test runs both Steps and verifies the returned shop details.
