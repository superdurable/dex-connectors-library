# Yuandian Rust connector

Read selected business registration facts for one company. The [example Flow](examples/get_company_profile.rs) uses the static `yuandian` connection and completes on `found`.

Configure the `yuandian` connection in Dex Web and pass the project environment to the Worker. See the [connection guide](../README.md) for the required credentials.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `cargo run --example get_company_profile`. Start `RustYuandianGetCompanyProfile` with input `{"creditCode":"91110108MA0074PN30"}`.

Run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/get_company_profile.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/yuandian-rust-company-profile --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
