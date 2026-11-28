# Wangdian Rust connector

The [shop listing Flow](examples/list_shops.rs) calls `listShops` on the `wangdian` connection. Supply a zero-based `page` and a `pageSize` between 1 and 100, or zero to request 30. The result includes the total shop count and next page. Shop IDs are decimal strings and retain leading zeros.

Follow the [provider connection guide](../README.md) to obtain credentials. The connector signs form requests to `https://openapi.huice.com/openapi/shop.php`. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The Worker loads its named connection with the SDK project loader. Run the example and provider tests from the package directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_shops
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Start `RustWangdianListShops` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned shop page. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/list_shops.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/wangdian-rust --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
