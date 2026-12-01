# Trello connector for Rust

The `dex-connector-atlassian-trello` package reads Trello cards through a
Dex Worker. Create a connection named `trello` in your Dex Web project and
follow the [Trello authorization guide](../README.md#authentication).

| Flow | Operation | Result |
| --- | --- | --- |
| [Get a card](examples/get_card.rs) | `getCard` | A card by its 24-character Trello ID |
| [List cards](examples/list_cards.rs) | `listCards` | A page of cards from one board or list, with optional archive and due filters |

For another page, pass the returned `next_before` as the next request's
`before` cursor. Both Flows wire the success branch and leave the optional
failure branches unwired.

Run the examples from this package directory with a Dex project and server
configured in the environment.

```sh
cargo run --example get_card
cargo run --example list_cards
```

To test against the workspace Connector SDK before it is published, start a
local Dex development server, set `DEX_FLOW_SERVICE_ADDRESS` to its server
address, and run the pinned tests with a local SDK override.

```sh
cargo test --locked --all-targets \
  --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'
```

The tests replay the Go-recorded provider scenarios. The example tests run
each Flow on a local Dex Worker and Client, using a local HTTP service that
returns a transient 503 before the recorded Trello response. Live Trello
credentials and the real provider response were not verified for these Rust
Flows.
