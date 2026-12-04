# Doc2X Rust connector

Read the status of an existing PDF parsing task. The [example Flow](examples/get_parse_status.rs) uses the static `doc2x` connection and completes on `found`.

Configure the `doc2x` connection in Dex Web and pass the project environment to the Worker. See the [connection guide](../README.md) for the required credentials.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_parse_status`. Start `RustDoc2XGetParseStatus` with input `{"uid":"task-123"}`.

Run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/get_parse_status.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/doc2x-rust-task --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
