# Figma connector for Rust

Each example starts a Worker with an operation-specific Query Step from `dex_connector_figma`. Configure a project connection named `figma` with a personal access token using the [connection guide](../README.md#connection). The client resolves the token for every attempt.

| Example | Input | Result |
| --- | --- | --- |
| [`getFile`](examples/get_file.rs) | File key | File metadata and the full document tree |
| [`getFileComments`](examples/get_file_comments.rs) | File key | Comment IDs and messages in provider order |
| [`getFileNodes`](examples/get_file_nodes.rs) | File key and 1–100 node IDs such as `1:2` | File metadata and a document subtree per returned node ID |

Reads default to 30 seconds and 8 MiB per response. A missing file selects `notFound`. The examples wire the successful branch and let Dex retry temporary provider failures. A response containing the connection token selects `defect`.

## Run from this directory

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. The tests replay Go recordings and run each Flow through a real Worker with a local HTTP provider.


```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With the Figma connection configured in the Dex project, replace `test --all-targets --locked` with `run --example get_file`, `run --example get_file_comments`, or `run --example get_file_nodes`.

Generate and lint the FDG 2.0 files.

```sh
dexcli visualize examples/get_file.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/figma-rust-get_file
dexcli visualize examples/get_file_comments.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/figma-rust-get_file_comments
dexcli visualize examples/get_file_nodes.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/figma-rust-get_file_nodes
```
