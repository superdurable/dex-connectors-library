# Pingcap TypeScript connector

`@superdurable/connector-pingcap` implements the read-only `listProjects` Query. It resolves provider credentials for each call and returns the generated contract. Provider 429, 503, transport, and other temporary failures use Dex retry; provider refusal, malformed response, and local defects select optional branches.

`examples/basic/` contains a runnable Dex Flow, Worker, and Client using the static `pingcap` connection. Run `npm run check` for Go-recorded provider replay. Run `npm run test:integration` against `dexcli dev -open=false` for real Dex retry and persistence verification. Live provider authorization remains unverified without a user-controlled connection.

Digest challenges support comma-separated `qop` choices containing `auth` and preserve backslashes in unquoted parameters. An incomplete challenge or a trailing separator selects `providerRejected` before a signed request is sent.
