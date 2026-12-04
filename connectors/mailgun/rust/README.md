# Mailgun connector for Rust

Each example starts a Worker for one Flow. `list_domains` reads an account page, `get_events` reads events from a sending domain, and `send_message` submits text or HTML email through a verified domain. The send returns the confirmed Mailgun message ID. An ambiguous send can be repeated within the configured budget and may produce a duplicate. A persisted confirmation completes the operation without another send.

Configure the named `mailgun` connection using the [Mailgun setup guide](../README.md). Set `DEX_CONNECTOR_CONFIG_FILE` to the project connection file saved by Dex Web. Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address. From this directory, start the domain-list Worker.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_domains
```

Run the Go replay suite and all three Worker examples against a loopback fixture, then render their Flow Definition Graphs.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
for flow in examples/*.rs; do
  dexcli visualize "$flow" --language rust --schema-version 2.0 --lint app --json --open=false --out "/tmp/$(basename "$flow" .rs)"
done
```

The static Rust graph reports the SDK QueryStep or MutationStep as external to the example source. The Worker integration tests verify that the operation reaches its completion Step.
