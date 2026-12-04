# GitLab TypeScript connector

`@superdurable/connector-gitlab` implements all 16 operations in the [connector manifest](../connector.yaml). The [operation table](../README.md#operations) describes inputs, outputs, and branches. Use `SignedInteger` and `exactIntegerJSONCodec` for IDs, issue IIDs, and pagination inputs that can exceed JavaScript’s safe integer range.

Use `newProjectConnection(project, ConnectionName)` to bind the `gitlab` connection declared in your Dex project. The runnable [get-project example](examples/get-project/README.md) shows the Worker and starter. It uses `DEX_FLOW_SERVICE_ADDRESS` when set. Configure `access_token` in Dex Web Connections; never place it in Flow input. The token needs `read_api` for reads and `api` for writes.

`updateIssueLabels` replaces the complete label set. An empty, null, or omitted `labels` value sends an empty form field and clears all labels.

Run `npm ci && npm run check` for the package suite. For a real Dex integration test, start `dexcli dev` and set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address before `npm run test:integration`.
