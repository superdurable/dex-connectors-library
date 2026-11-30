# Deel TypeScript connector

Supports `getContract`, `listContracts`, `listContractTasks`, `listContractAmendments`, and `listTerminationReasons`. List results include only the documented identity and workflow fields. Use the returned `nextCursor` to continue a paginated query. Go-recorded conformance checks exact requests, branches, retries, and outputs.

Create a Deel organization token with `contracts:read` under **More > Developer > Access Tokens** and save it as `api_token` in Dex Web Connections. Leave `baseUrl` blank for Sandbox or set `https://api.letsdeel.com/rest` for Production. See the [connection guide](../README.md) and [runnable example](examples/contract-inspection/README.md). Live provider authorization remains unverified.

When constructing a connection with custom operations, supply implementations for all five queries. The package mock provides them for tests.
