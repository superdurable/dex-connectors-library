# iFLYTEK Spark chat for Rust

Start the Worker with the named project connection `iflytek`. Pass one nonblank `prompt` of up to 2,000 Unicode characters. The Flow returns assistant text, the selected model and the provider's input, output and total token counts. [Flow and Worker](examples/create_chat_completion.rs)

Configure the Spark HTTP API password for the chosen model in Dex Web. A repeated generation may incur another charge, so the default policy allows three attempts in five minutes. [Connection setup](../README.md)

Run these commands from this package. The integration test requires a running Dex server and serves provider replies locally.

```sh
cargo test --locked --tests
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --example create_chat_completion
cargo run --example create_chat_completion
dexcli visualize examples/create_chat_completion.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/spark-rust --open=false
```

To build against the SDK in this checkout, add `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` to the Cargo command.

The Rust graph analyzer reports the external Query Step as unresolved. The Worker test executes the transition after two retries.
