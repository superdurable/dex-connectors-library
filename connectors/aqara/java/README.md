# Aqara device list for Java

The Worker opens the project connection named `aqara` and registers a Flow that returns one page of devices. Pass `pageNum` and `pageSize` as integers. Zero selects page one or fifty devices, respectively. The result preserves signed 64-bit counts and includes each device's ID, model, and online status. [Flow](examples/io/superdurable/dexconnectors/aqara/ListDevicesFlow.java) · [Worker](examples/io/superdurable/dexconnectors/aqara/AqaraWorker.java)

Configure the AppID, KeyID, AppKey and authorized access token in Dex Web. The Step resolves the current credentials and signs each attempt with a new nonce and timestamp. Replace the token in the connection when you renew it. [Connection setup](../README.md)

Build and test from this directory. The Worker test requires a running Dex server and uses a local Aqara endpoint.

```sh
./gradlew --include-build ../../../sdkjava build
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 ./gradlew --include-build ../../../sdkjava dexDevTest
./gradlew --include-build ../../../sdkjava aqaraWorker
dexcli visualize examples/io/superdurable/dexconnectors/aqara/ListDevicesFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/aqara-java --open=false
```

The Java static analyzer marks the shared Query Step as unresolved and the result Step as unreachable. The Worker test verifies the transition through a retry.
