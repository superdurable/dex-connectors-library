# Chinaz connector for Rust

The [site metadata Flow](examples/get_site_tdk.rs) sends a lowercase public hostname to the Chinaz Site TDK API. It returns the requested domain, indexed title, keywords, description, and reported IP address. A domain must contain at least two labels and may have up to 253 characters.

In Dex Web, configure a connection named `chinaz` with the [Chinaz API key](../README.md). The client resolves the key for each request. The default endpoint is `https://apidatav2.chinaz.com`, the request timeout is 15 seconds, and the response limit is 1 MiB. The example wires the `found` branch. Missing site data selects `notFound`. Temporary provider failures retry under the manifest policy.

## Run and verify

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. Run the tests from this directory. They replay Go-recorded multipart exchanges and run the example on Dex with a local HTTP provider that returns a 503 before a successful lookup.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With the project connection configured, start the Worker.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_site_tdk
```

Generate and lint the FDG 2.0 graph.

```sh
dexcli visualize examples/get_site_tdk.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/chinaz-rust-site
```

The single-file analyzer cannot resolve the external Query Step’s branches. The Worker test verifies the transition to the return Step.
