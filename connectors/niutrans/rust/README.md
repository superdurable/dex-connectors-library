# NiuTrans Rust connector

The [translation Flow](examples/translate_text.rs) calls `translateText` on the `niutrans` connection. Supply `text`, `from`, and `to`. Select different source and target language codes. The operation accepts up to 1000 Unicode code points and returns `translatedText`.

Follow the [provider connection guide](../README.md) to obtain credentials. A retry can incur another translation charge. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The Worker loads its named connection with the SDK project loader. Run the example and provider tests from the package directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example translate_text
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Start `RustNiuTransTranslateText` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and completed translation. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/translate_text.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/niutrans-rust --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
