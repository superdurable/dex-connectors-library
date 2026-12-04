# EasyAPI connector for Rust

The [shop Flow](examples/query_shop.rs) runs `queryShop` for an authorized company. Supply the company's uppercase alphanumeric tax number in `taxNumber`. The result contains its signed 64-bit `shopId`, registered name, service state and expiry time. A response that echoes the service key, secret or tax number into a returned text field selects `invalidResponse`.

Set up the key pair on the [EasyAPI E-Invoice console](https://fapiao.easyapi.com/console/) under **服务认证**, then save it in the protected `app_key` and `app_secret` fields of the `easyapi` Dex connection. The Worker resolves both on each attempt. Requests default to 15 seconds and responses to 262144 bytes. HTTP 408, 429, and 5xx responses retry under the Step policy. A definite HTTP refusal or API rejection selects `providerRejected`.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example query_shop`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/query_shop.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/easyapi-rust
```
