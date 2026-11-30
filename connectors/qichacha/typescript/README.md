# Qichacha TypeScript connector

`@superdurable/connector-qichacha` implements the read-only `getEnterpriseBasicDetails` Query. It resolves provider credentials for each call and returns only the fields declared by the generated contract. Provider 429, 503, transport and other retryable failures use Dex retry; provider refusal, malformed response and local defects select optional branches.

`examples/basic/` contains a runnable Dex Flow, Worker and Client. `npm run check` replays all Go-recorded provider scenarios. Run `npm run test:integration` against `dexcli dev -open=false` for real Dex retry and persistence verification. Live provider authorization remains unverified without a user-controlled connection.

The keyword limit is 1000 UTF-8 bytes. A multibyte enterprise name can reach the limit in fewer than 1000 characters. A missing credit code is returned as an empty string.
