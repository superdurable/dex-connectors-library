# Vercel TypeScript connector

Install `@superdurable/connector-vercel@0.2.0` with `@superdurable/connectors-sdk` and `@superdurable/dex`.

`VercelClient` supports all 15 deployment, project, and project domain operations. Bind it with `newConnection`, or load the static `vercel` connection from Dex Web with `newProjectConnection`. The checked-in [lookup Flow](examples/vercel-lookup/README.md) shows a Worker and starter using `newGetDeploymentStep`.

The connection uses a secret Vercel access token from [Account Settings > Tokens](https://vercel.com/account/tokens). It reads `baseUrl`, `timeout`, and `maxResponseBytes` from the project connection. An empty team ID reads the personal account; a nonempty team ID selects a team. Results and receipts never contain the token.

HTTP 408, 409, 429, 5xx, and transport failures retry. HTTP 404 takes `notFound` for `getDeployment`; other conclusive errors take `providerRejected`. Malformed or oversized HTTP 200 responses take `invalidResponse`. Invalid local input or credentials take `defect`.

The conformance suite replays Go-recorded requests and outputs for all 15 operations. Local integration runs the lookup and new resource Flows through real Dex with a Vercel stand-in. Live Vercel authorization and provider behavior remain unverified.

Custom connections using `newConnectionWithOperations` must bind the 13 added handlers. Deployment creation timestamps and pagination cursors are `SignedInteger` values. Use `exactIntegerJSONCodec` when decoding Flow results or persisting Attributes carrying these fields. [Lookup example](examples/vercel-lookup/flow/workflow.ts)
