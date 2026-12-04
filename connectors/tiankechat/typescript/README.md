# TiankeChat TypeScript connector

`@superdurable/connector-tiankechat` implements the read-only `listKnowledgeEntries` Query. It resolves provider credentials for each call and returns only the fields declared by the generated contract. Provider 429, 503, transport and other retryable failures use Dex retry; provider refusal, malformed response and local defects select optional branches.

`examples/basic/` contains a runnable Dex Flow, Worker and Client. `npm run check` replays all Go-recorded provider scenarios. Run `npm run test:integration` against `dexcli dev -open=false` for real Dex retry and persistence verification. Live provider authorization remains unverified without a user-controlled connection.

Use the exported `exactIntegerJSONCodec` for the page result and its persisted Attributes. It preserves integer values above JavaScript’s safe integer range as native raw JSON numbers. The [runnable Flow](examples/basic/flow.ts) uses it at both boundaries.

Version 0.2.0 requires Dex TypeScript SDK 1.45.4 or later. When migrating from 0.1.x, use the result codec in the example wherever your Flow persists or returns the page.
