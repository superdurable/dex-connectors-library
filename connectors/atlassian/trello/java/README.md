# Trello connector for Java

Create a hosted Dex project connection named `trello` and follow the
[Trello authorization guide](../README.md#authentication). The connection
supplies the Trello API key and user token to the Worker.

| Flow | Operation | Result |
| --- | --- | --- |
| [Get a card](examples/io/superdurable/dexconnectors/trello/GetCardFlow.java) | `getCard` | A card, its list, and public member profiles |
| [List cards](examples/io/superdurable/dexconnectors/trello/ListCardsFlow.java) | `listCards` | A page of cards from one board or list, with optional archive and due filters |
| [Create a card](examples/io/superdurable/dexconnectors/trello/CreateCardFlow.java) | `createCard` | The new card ID and links |
| [Update a card](examples/io/superdurable/dexconnectors/trello/UpdateCardFlow.java) | `updateCard` | The card confirmed by a read after the update |
| [Add a comment](examples/io/superdurable/dexconnectors/trello/AddCommentFlow.java) | `addComment` | The added comment action ID |
| [Watch card changes](examples/io/superdurable/dexconnectors/trello/CardChangedFlow.java) | `cardChanged` | A Flow starts for each observed card action |

Pass the returned `nextBefore` as `before` for the next page. When due
filters are set, a page can have no matching cards and still return a cursor.

Creation and comments use a durable checkpoint to cap possible sends. The
`uncertain` branch reports a write that may have taken effect. Card updates
retry when the read-back cannot confirm the requested changes.

Run the Worker from this directory with the hosted project environment set.
The checkout supplies the Java Connector SDK during development.

```sh
./gradlew --include-build ../../../../sdkjava trelloWorker
```

For `cardChanged`, save the board URL or board ID on the `board-card-changes`
binding for the `trello` connection. The first run records the baseline. Later
polls deliver actions oldest first and reuse the same Flow ID for each action.
The project stores pending deliveries before it advances the cursor. A changed
board or rejected cursor seeds a new baseline. See the
[polling contract](../README.md#cardchanged-trigger) for paging and rate limits.

```sh
./gradlew --include-build ../../../../sdkjava trelloCardChangedWorker
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex development server and run
the replay and Worker tests.

```sh
./gradlew --include-build ../../../../sdkjava check dexDevTest
```

The tests replay the Go recordings for all five operations. The Worker tests
exercise the Flows against a local HTTP service that returns 503 before success,
including a 503 during read-back after an accepted card update. The trigger tests
replay Go's requests, cursors, and events, then check cursor restore, reset, and
deduplication on a local Dex Worker. Live Trello authorization, polling a real
board, and saving the watched board through Dex Web still need verification.

The Java Flow visualizer warns about input types and SDK Steps declared
outside each example source. The Worker test exercises the branches through
their completion Steps.
