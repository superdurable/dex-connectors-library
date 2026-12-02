# Front TypeScript connector

`@superdurable/connector-front` v0.2.0 supplies all 14 Front operations for Dex TypeScript Flows. Operation-specific Step factories, model validators, connection contracts, and mocks are generated from [`connector.yaml`](../connector.yaml) and the Go model types. Run `go run ./cmd/connectorctl generate connectors/front/connector.yaml` from the repository root after changing either source.

Use Node.js 22 or 24 and Dex TypeScript SDK 1.28.0 or newer. Create a secret Front API token in [Front Settings > Developers > API Tokens](https://app.frontapp.com/), grant the read, write, and send permissions needed by your Flow, and save it as the `api_token` credential in a Dex Web Connection. At Worker startup, load the project with `loadFromEnvironment()` and pass the static `ConnectionName` to `newProjectConnection`, as in the [runnable example](examples/find-contact/). Keep the token out of Flow inputs, Attributes, results, Streams, and logs.

| Factory | Front operation | Happy branch |
| --- | --- | --- |
| `newSearchConversationsStep` | Search one bounded conversation page | `searched` |
| `newGetConversationStep` | Read one conversation with messages and comments | `found` |
| `newReplyToConversationStep` | Send a reply or add an internal comment | `replied` |
| `newUpdateConversationStep` | Set status, assignee, and tags | `updated` |
| `newFindContactByEmailStep` | Look up a contact email alias | `found` |
| `newGetContactStep` | Read a contact by ID | `found` |
| `newListContactsStep` | List one page of contacts | `listed` |
| `newListInboxesStep` | List visible inboxes | `listed` |
| `newListTagsStep` | List one page of tags | `listed` |
| `newListTeammatesStep` | List visible teammates | `listed` |
| `newGetMessageStep` | Read a message by ID | `found` |
| `newListConversationMessagesStep` | List one conversation message page | `listed` |
| `newListConversationCommentsStep` | List the internal comments in a conversation | `listed` |
| `newSendNewMessageStep` | Send from a channel and return the accepted message UID | `sent` |

Every other branch is optional, so an unwired branch fails the Flow. New messages, replies, and comments use the SDK single-dispatch fence: Front has no provider idempotency key, so an ambiguous send is resent while the manifest send cap allows and selects `uncertain` at the cap. An accepted new message provides a UID for read-back on later attempts. Updates set absolute values and read back the conversation, so they can retry safely.

If you bind custom operations with `newConnectionWithOperations`, include the nine new handlers in v0.2.0. The standard client-backed constructors bind them automatically.

Run `npm ci`, `npm run check`, and `npm run test:integration` with a local `dexcli dev` address. The package replays the Go-recorded provider scenarios; the integration test runs the checked-in Flows through a real Dex Worker and Client against a local Front-compatible fixture. Authenticated Front authorization, reads, and message delivery remain unverified.
