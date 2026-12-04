# Buffer TypeScript connector

Install `@superdurable/connector-buffer@0.2.0`. The package requires
`@superdurable/connectors-sdk@0.12.0` and `@superdurable/dex>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Organization and channel | `newListOrganizationsStep`, `newListChannelsStep`, `newGetChannelStep` |
| Idea | `newCreateIdeaStep`, `newListIdeasStep` |
| Post | `newGetPostStep`, `newListPostsStep`, `newCreatePostStep`, `newCreateScheduledPostStep`, `newPublishPostNowStep`, `newEditPostStep`, `newDeletePostStep` |

Pass `endCursor` back as `after` when `hasNextPage` is true.
Idea and post creation use bounded dispatch and select `uncertain` when
Buffer may have processed all allowed sends. Set `maxSends` on a creation
Step to control its send cap. See the [operation contract](../README.md).

Supply all 12 operation bindings if you call `newConnectionWithOperations`
directly. The generated mocks supply manifest defaults.

Configure the private `buffer` connection and run the
[example Worker](examples/channel-read/README.md). Run `npm ci && npm run check`
for the package checks and Go-recorded conformance. With
`DEX_FLOW_SERVICE_ADDRESS` set to the gRPC address of a running `dexcli dev`,
run `npm run test:integration` for real Dex integration against
synthetic Buffer responses.
