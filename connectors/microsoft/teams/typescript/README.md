# Microsoft Teams TypeScript connector

`@superdurable/connector-microsoft-teams@0.2.0` provides all ten [Microsoft Teams operations](../README.md) for Dex Flows. Create a named Microsoft Teams OAuth connection in Dex Web before running the [thread-replies example](examples/list-thread-replies/README.md). Live Microsoft authorization and provider calls remain unverified.

In 0.2.0, custom connection bindings must supply the six added resource queries. The standard connection factories supply them automatically.

Posts follow the Go connector's duplicate-safe posting rules: an unknown outcome is read back when possible and resent only while possible sends stay below `maxSends` (default 3), and `uncertain` is selected only at that cap or when several matching messages are found.

A failed read of a non-2xx Graph error body retains the HTTP status, so 429 remains retryable and a 404 read remains `notFound`. Thread cursors compare decoded paths as Go does.


The [resource query Flows](examples/list-thread-replies/operations.ts) use the same
`microsoft-teams-incident` connection as the thread-reply Flow. Start
`TeamsListChatsTypeScript` with input `{}` to list the signed-in user's chat metadata.
Pass a returned `nextCursor` to the same list Flow to continue the collection.
The local Dex integration tests cover both pages of each collection and a
throttled chat-list request.
