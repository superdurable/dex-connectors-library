# Polyv TypeScript connector

`@superdurable/connector-polyv` implements the read-only `listChannels` Query. It resolves provider credentials for each call and returns the generated contract. Provider 429, 503, transport, and other temporary failures use Dex retry; provider refusal, malformed response, and local defects select optional branches.

`examples/basic/` contains a runnable Dex Flow, Worker, and Client using the static `polyv` connection. Run `npm run check` for Go-recorded provider replay. Run `npm run test:integration` against `dexcli dev -open=false` for real Dex retry and persistence verification. Live provider authorization remains unverified without a user-controlled connection.

The Query preserves numeric IDs up to 64 digits and leading zeroes in string IDs. A returned ID containing the account’s signing secret selects the terminal `defect` branch.
