# Shoplazza connector for Java

The [shop inspection Flow](examples/io/superdurable/dexconnectors/shoplazza/GetShopFlow.java) reads the connected store’s ID, name, domain and currency. The query takes an empty input object and preserves the positive signed 64-bit store ID.

Configure the [Shoplazza connection](../README.md) in Dex Web under the name `shoplazza`. Set `shopDomain` to the lowercase system hostname ending in `.myshoplaza.com`. The client resolves the access token for every attempt. The request timeout defaults to 10 seconds and the response limit defaults to 256 KiB. The Flow wires the `found` branch. Provider rate limits and availability failures retry under the manifest policy.

## Run and verify

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. Run these commands from this directory. The tests replay Go recordings and verify a 503 retry and persisted store ID through a real Dex Worker and local HTTP provider.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the connection configured in the project, start the Worker.

```sh
./gradlew --include-build ../../../sdkjava shoplazzaWorker
```

Generate and lint the FDG 2.0 graph.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/shoplazza/GetShopFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/slz-java-shop
```

The single-file analyzer cannot resolve the external Query Step’s branch targets. The Worker test exercises the transition to completion.
