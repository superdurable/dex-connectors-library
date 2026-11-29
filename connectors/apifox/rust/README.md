# Apifox Rust connector

Summarize a project’s exported OpenAPI definition. The [example Flow](examples/get_project_api_summary.rs) uses the static `apifox` connection and completes on `found`.

Configure the `apifox` connection in Dex Web and pass the project environment to the Worker. See the [connection guide](../README.md) for the required credentials.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_project_api_summary`. Start `RustApifoxGetProjectAPISummary` with input `{"projectID":"123"}`.

Run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/get_project_api_summary.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/apifox-rust-summary --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
