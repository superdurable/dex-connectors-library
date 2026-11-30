# UCloud TypeScript connector

`@superdurable/connector-ucloud` implements the read-only `getRegion` Query. It resolves provider credentials for each call and returns only the fields declared by the generated contract. Provider 429, 503, transport and other retryable failures use Dex retry; provider refusal, malformed response and local defects select optional branches.

`examples/basic/` contains a runnable Dex Flow, Worker and Client. `npm run check` replays all Go-recorded provider scenarios. Run `npm run test:integration` against `dexcli dev -open=false` for real Dex retry and persistence verification. Live provider authorization remains unverified without a user-controlled connection.

`RegionInfo.regionId` uses `SignedInteger`. IDs inside the safe JavaScript integer range are numbers. Larger IDs retain their exact decimal token. The runnable example uses `exactIntegerJSONCodec()` when passing results between Steps, storing them in an Attribute, and reading the Flow output.
