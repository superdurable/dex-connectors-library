# Trello connector for Java

Create a hosted Dex project connection named `trello` and follow the
[Trello authorization guide](../README.md#authentication). The connection
supplies the Trello API key and user token to the Worker.

| Flow | Operation | Result |
| --- | --- | --- |
| [Get a card](examples/io/superdurable/dexconnectors/trello/GetCardFlow.java) | `getCard` | A card, its list, and public member profiles |
| [List cards](examples/io/superdurable/dexconnectors/trello/ListCardsFlow.java) | `listCards` | A page of cards from one board or list, with optional archive and due filters |

Pass the returned `nextBefore` as `before` for the next page. When due
filters are set, a page can have no matching cards and still return a cursor.

Run the Worker from this directory with the hosted project environment set.
The checkout supplies the Java Connector SDK during development.

```sh
./gradlew --include-build ../../../../sdkjava trelloWorker
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex development server and run
the replay and Worker tests.

```sh
./gradlew --include-build ../../../../sdkjava check dexDevTest
```

The tests replay the Go recordings for both operations. The Worker tests
exercise the Flows and compare their outputs after a local HTTP service
returns 503. Live Trello authorization, provider response behavior, and the
Dex Web connection setup still need verification.
