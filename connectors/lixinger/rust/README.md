# Lixinger connector for Rust

The [Rust Worker](examples/list_stock_companies.rs) runs the [stock-company lookup Flow](examples/list_stock_companies.rs) using the `lixinger` project connection. Supply one to one hundred distinct six-digit A-share codes. The Flow returns the matching companies in provider order. Each result includes the stock code, listing name, exchange, and listing status when supplied.

Configure the OpenAPI token under [Dex Web Connections](../README.md#connection). The client resolves the current token on every request and sends it in the JSON body to the official HTTPS endpoint. A reflected credential selects `defect` before the company data enters Dex. The manifest supplies a ten-second timeout and a 2 MiB response limit.

## Run and verify

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this module, replay the recorded Go provider scenarios and exercise a retry through a real Dex Worker with a local HTTP fixture.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With the named project connection configured, start the Worker and generate its FDG 2.0 graph.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_stock_companies
dexcli visualize examples/list_stock_companies.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/lixinger-rust
```
