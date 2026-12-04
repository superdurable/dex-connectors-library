# Cohere connector for Rust

Create the [Cohere connection](../README.md#connection) named `cohere`. Each attempt resolves its API key from the project. The manifest supplies a 30-second timeout and a 4 MiB response limit. A retry can incur another provider charge.

| Example Flow | Input | Result |
| --- | --- | --- |
| [chat](examples/chat.rs) | Model, conversation and optional maximum output token count | Response ID, text and finish reason |
| [embed](examples/embed.rs) | Model, texts and input type | Response ID and ordered float vectors |
| [rerank](examples/rerank.rs) | Model, query, documents and optional result count | Document indices and relevance scores |

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. From this directory, run the Go-recorded scenarios and the real Worker tests. Each example checks the request on both sides of a 503 retry.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With the project connection configured, start the chat Worker (use `embed` or `rerank` for the other examples).

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example chat
```

Generate and lint the FDG 2.0 examples.

```sh
dexcli visualize examples/chat.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cohere-rust-chat
dexcli visualize examples/embed.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cohere-rust-embed
dexcli visualize examples/rerank.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/cohere-rust-rerank
```

The single-file analyzer leaves the external Query Step unresolved. The Worker tests exercise its transition to the return Step.
