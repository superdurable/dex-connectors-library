# Meiqia TypeScript connector

`@superdurable/connector-meiqia` implements the read-only `getConversation` Query. It resolves provider credentials for each call and returns only the fields declared by the generated contract. Provider 429, 503, transport and other retryable failures use Dex retry; provider refusal, malformed response and local defects select optional branches.

`examples/basic/` contains a runnable Dex Flow, Worker and Client. `npm run check` replays all Go-recorded provider scenarios. Run `npm run test:integration` against `dexcli dev -open=false` for real Dex retry and persistence verification. Live provider authorization remains unverified without a user-controlled connection.

## Numeric IDs

Version 0.2.0 widens `conversationID` to `SignedInteger`. Safe integers remain ordinary numbers. For larger IDs, pass the original JSON numeral to `parseExactIntegerJSON` and validate it with `decodeSignedInteger`. Use `exactIntegerJSONCodec` on receiving Steps, Attributes, and when reading the Flow result. The [lookup example](examples/basic/flow.ts) shows the Step and Attribute bindings.
