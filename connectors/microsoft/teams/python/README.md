# Microsoft Teams Python connector

`dex-connector-microsoft-teams==0.2.0` provides all ten [Microsoft Teams operations](../README.md) for Dex Flows. Configure a named Microsoft Teams connection in Dex Web before running a Flow. Live Microsoft authorization and provider calls have not been verified.

In 0.2.0, custom connection bindings must supply the six added resource queries. The standard connection factories supply them automatically.

Posts follow the Go connector's duplicate-safe posting rules: an unknown outcome is read back when possible and resent only while possible sends stay below `max_sends` (default 3), and `uncertain` is selected only at that cap or when several matching messages are found.

Decoded sender IDs and Graph request IDs retain printable values up to 128 bytes; message type, importance, and content type are limited to 64 bytes.


The [resource query Flows](examples/list_thread_replies/operations.py) use the same
`microsoft-teams-incident` connection as the thread-reply Flow. Start
`TeamsListChatsPython` with input `{}` to list the signed-in user's chat metadata.
Pass a returned `nextCursor` to the same list Flow to continue the collection.
The local Dex integration tests cover both pages of each collection and a
throttled chat-list request.
