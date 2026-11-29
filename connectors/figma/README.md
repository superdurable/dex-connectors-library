# Figma connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/figma/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/figma`.

`github.com/superdurable/dex-connectors-library/connectors/figma/go` exposes read-only Dex Query Steps against Figma's public REST API. Its API key is resolved from the named connection for each call and is never placed in a URL, receipt, or Flow state. All five language packages support the three operations below. File and node reads use the `file_content:read` scope.

## Connection

In Dex Web Connections, create a `figma` connection named `figma`. Open [Account menu > Settings > Security > Personal access tokens > Generate new token](https://www.figma.com/settings), create the token, and paste it into the secret `api_key` field. Leave `baseUrl`, `timeout`, and `maxResponseBytes` blank for their displayed defaults. Figma needs both file_content:read and file_comments:read token scopes.

The Python package is [`dex-connector-figma`](python/README.md), imported as
`dex_connectors.figma`.

The TypeScript package is [`@superdurable/connector-figma`](typescript/README.md).
It provides generated operation-specific Step factories, a call-time credential
client, and a [runnable Dex Flow](typescript/examples/figma-lookup/README.md)
that reads a file and its comments using the static `figma` connection.

The [Java package](java/README.md) and [Rust crate](rust/README.md) each include runnable Flows for all three operations.

## Operations

| Operation | Official API reference |
| --- | --- |
| `getFile` | [Figma getFile](https://developers.figma.com/docs/rest-api/file-endpoints/) |
| `getFileComments` | [Figma getFileComments](https://developers.figma.com/docs/rest-api/comments-endpoints/) |
| `getFileNodes` | [Figma GET file nodes](https://developers.figma.com/docs/rest-api/file-endpoints/) |

Each operation returns a bounded, typed response. A 404 on a single-resource read selects `notFound`; other definitive 4xx select `providerRejected`; 408, 409, 429, 5xx, and interrupted reads Retry under the default one-hour budget. Malformed and oversized JSON selects `invalidResponse`. Invalid local input or missing credentials selects `defect` before a request. A successful response that echoes the personal access token selects `defect` before its content can enter a Flow result.

## Mocks

The generated `figmamock` package includes one default Meridian answer per operation and an invalid-key rejection for each. The defaults describe a consistent set of project, lead, sheet, or file records.

## Example

The runnable [example](go/examples/figma-lookup/README.md) registers a Worker and a Flow using the static `figma` connection. It reads the file, its root node, and comments. Its mock-backed real-Dex integration test and deterministic mapping tests pass locally.

## Live verification

The API endpoint, authentication, fields, and HTTP statuses above were checked against the linked official docs. Provider authorization, account permissions, and live responses have not been exercised.
