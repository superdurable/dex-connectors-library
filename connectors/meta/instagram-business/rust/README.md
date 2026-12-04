# Instagram Business Rust connector

Each example registers a read-only Flow on the `instagram-business` connection. The caller supplies a numeric ID and can request a subsequent media page with the cursor returned by the preceding call.

| Flow | Input | Output |
| --- | --- | --- |
| [RustInstagramBusinessGetAccount](examples/get_account.rs) | `igUserId` | `InstagramAccount` |
| [RustInstagramBusinessGetMedia](examples/get_media.rs) | `mediaId` | `InstagramMedia` |
| [RustInstagramBusinessListMedia](examples/list_media.rs) | `igUserId`, optional `after` | `MediaListPage` |

Configure the token following the [Meta authorization guide](../README.md). The examples load the project connection from the Worker environment. Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From this directory, run the selected example or verify every query with the checkout SDK.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' run --example get_account
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' test --locked --all-targets
```

The Worker tests run against a local Graph API fixture that returns HTTP 503 on the first read and the recorded success response on retry. Generate the FDG 2.0 graph for any example by substituting its source path in this command.

```sh
dexcli visualize examples/get_account.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/instagram-account-rust --open=false
```

The source visualizer warns about the SDK Query Step and its completion edge. The Worker tests exercise this transition.
