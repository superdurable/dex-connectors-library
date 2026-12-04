# Shoplazza TypeScript connector

`@superdurable/connector-shoplazza` implements the read-only `getShop` Query. It resolves provider credentials for each call and returns only the fields declared by the generated contract. Provider 429, 503, transport and other retryable failures use Dex retry; provider refusal, malformed response and local defects select optional branches.

`examples/basic/` contains a runnable Dex Flow, Worker and Client. `npm run check` replays all Go-recorded provider scenarios. Run `npm run test:integration` against `dexcli dev -open=false` for real Dex retry and persistence verification. Live provider authorization remains unverified without a user-controlled connection.

## Store ID precision

`GetShopOutput.id` is a `SignedInteger`. Safe IDs remain JavaScript numbers. Larger IDs retain the original integer token. Use `JSON.stringify(shop.id)` for an exact decimal string and `exactIntegerJSONCodec` when persisting metadata or reading a Flow result. The [Flow](examples/basic/flow.ts) and [starter](examples/basic/start.ts) show both codec boundaries.
