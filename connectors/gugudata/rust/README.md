# GuGuData Rust connector

Segment Chinese text into comma-separated words. The [example Flow](examples/segment_text.rs) uses the static `gugudata` connection and completes on `segmented`.

Configure the `gugudata` connection in Dex Web and pass the project environment to the Worker. See the [connection guide](../README.md) for the required credentials.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example segment_text`. Start `RustGuGuDataSegmentText` with input `{"text":"计算机科学"}`.

Run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/segment_text.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/gugudata-rust-segment_text --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
