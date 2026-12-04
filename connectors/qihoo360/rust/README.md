# Qihoo360 Rust connector

The [example Flow](examples/generate_text.rs) accepts a nonempty prompt of up to 64 KiB of UTF-8
and a maximum output token count of 1 through 4096. Zero selects 1024.
The connector sends one nonstreaming chat completion request per Step attempt.
A normal stop returns `generated`, a length stop returns `truncated`,
and a provider content filter returns `blocked`. The example wires `generated`.

## Run the example

Configure the `qihoo360` connection in Dex Web Connections. The Worker loads its project from the environment, reads the model and request limits, and resolves `api_key` at each invocation. For a local connection, set `DEX_CONNECTOR_CONFIG_FILE` to the project file saved by Dex Web. Follow the [provider connection guide](../README.md) to create the key and select a model.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service, then start the
[Worker](examples/generate_text.rs) from this directory with `cargo run --locked --example generate_text`.
Start `RustQihoo360GenerateText` with `{"maxOutputTokens":256,"prompt":"Explain a deployment checkpoint."}`.

Generate the Flow Definition Graph with
`dexcli visualize examples/generate_text.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/qihoo360-rust`.
The analyzer marks the SDK Query Step as external and reports its return Step as unreachable.
The real Worker integration test exercises that transition.

## Verification

Run `cargo test --all-targets --locked` with a Dex service available. The tests replay the Go-recorded
HTTP requests and outputs and exercise a 503 retry through the example using a deterministic provider transport.
