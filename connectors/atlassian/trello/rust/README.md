# Trello connector for Rust

The `dex-connector-atlassian-trello` package reads, creates, updates, and
comments on Trello cards through a Dex Worker. Create a connection named `trello` in your Dex Web project and
follow the [Trello authorization guide](../README.md#authentication).

| Flow | Operation | Result |
| --- | --- | --- |
| [Get a card](examples/get_card.rs) | `getCard` | A card by its 24-character Trello ID |
| [List cards](examples/list_cards.rs) | `listCards` | A page of cards from one board or list, with optional archive and due filters |
| [Create a card](examples/create_card.rs) | `createCard` | The card ID and links |
| [Update a card](examples/update_card.rs) | `updateCard` | The card read back after applying the changes |
| [Add a comment](examples/add_comment.rs) | `addComment` | The comment action ID |
| [Watch card changes](examples/card_changed.rs) | `cardChanged` | A Flow starts with the Trello action and card IDs, plus comment text if present |

For another page, pass the returned `next_before` as the next request's
`before` cursor. The Flows wire the success branch and leave the optional
failure branches unwired.

Run the examples from this package directory with a Dex project and server
configured in the environment.

```sh
cargo run --example get_card
cargo run --example list_cards
cargo run --example create_card
cargo run --example update_card
cargo run --example add_comment
cargo run --example card_changed
```

The trigger example uses the `board-card-changes` binding on `trello`. Save
the watched board's Trello URL or board ID in the binding and restart the Worker.
A new binding records a baseline without starting Flows for earlier actions.
Later polls deliver new card actions oldest first and give each action a stable
Flow ID. The project inbox records deliveries before the saved cursor advances.
See the [polling behavior](../README.md#cardchanged-trigger) for lookback,
pagination, and cursor resets.

To test against the workspace Connector SDK before it is published, start a
local Dex development server, set `DEX_FLOW_SERVICE_ADDRESS` to its server
address, and run the pinned tests with a local SDK override.

```sh
cargo test --locked --all-targets \
  --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'
```

The tests replay the Go-recorded provider scenarios. The example tests run
each Flow on a local Dex Worker and Client, using a local HTTP service that
returns a transient 503 either before success or during the update read-back.
The trigger test also checks that the binding persists its cursor and starts a
Flow for a new action while skipping the baseline. The Rust Flows still need
verification with a live Trello account, including saving the board through
Dex Web and polling a real board after a restart.
