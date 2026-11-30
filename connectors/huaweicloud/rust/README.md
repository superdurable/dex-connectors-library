# Huawei Cloud IAM connector for Rust

Start the Flow with `{}` to list projects accessible to the configured IAM user. Each attempt obtains a new domain-scoped token before listing projects. The `found` branch returns the ID, name, enabled flag and domain ID for each project.

Configure the `huaweicloud` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file saved by Dex Web, then run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_accessible_projects`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/list_accessible_projects.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/huaweicloud-rust
```

Dex CLI v1.48.1 reports an unresolved SDK `QueryStep` and an unreachable completion Step in this source graph. The Worker integration test exercises that transition. The [Go example](../go/examples/list-projects/) also renders the connector binding in Dex Web.
