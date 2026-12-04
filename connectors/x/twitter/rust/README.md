# X Rust connector

Each example registers a read-only Flow on the `x-twitter` connection. Look up a Post by decimal ID, read a profile by handle (without `@`), or search public Posts from the last seven days. A search accepts a nonblank expression up to 4096 UTF-8 bytes. The optional page size is 10–100 and zero uses the provider default. Pass the returned `nextToken` to fetch a subsequent page for the same query.

| Flow | Input | Output |
| --- | --- | --- |
| [RustXGetUser](examples/get_user.rs) | `username` | `UserMetadata` |
| [RustXGetPost](examples/get_post.rs) | `postId` | `PostMetadata` |
| [RustXSearchRecentPosts](examples/search_recent_posts.rs) | `query`, optional `maxResults` and `nextToken` | `PostPage` |

Configure the token following the [X authorization guide](../README.md). The examples load the project connection from the Worker environment. Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From this directory, run the selected example or verify every query with the checkout SDK.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' run --example get_user
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' test --locked --all-targets
```

The Worker tests run against a local X API fixture that returns HTTP 503 on the first read and the recorded success response on retry. Generate the FDG 2.0 graph for any example by substituting its source path in this command.

```sh
dexcli visualize examples/get_user.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/x-user-rust --open=false
```

The source visualizer warns about the SDK Query Step and its completion edge. The Worker tests exercise this transition.
