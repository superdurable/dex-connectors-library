# Volcengine Java connector

The [ECS regions Flow](examples/io/superdurable/dexconnectors/volcengine/DescribeRegionsFlow.java) calls `describeRegions` on the `volcengine` connection. Pass `maxResults` (1–20, zero selects 10) and an optional `nextToken`. The Flow returns region IDs and a continuation token. Each request signs the region, service scope and canonical query using HMAC-SHA256. Follow the [connection guide](../README.md) to configure the access key ID and signing secret. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The example Worker reads `VOLCENGINE_ACCESS_KEY_ID` and `VOLCENGINE_SECRET_ACCESS_KEY` from its environment. `VOLCENGINE_BASE_URL` selects an optional trusted API endpoint. Applications with a loaded project can use `VolcengineClient.fromProject(project, "volcengine")` to resolve credentials at call time.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" volcengineWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

Start `JavaVolcengineDescribeRegions` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned region list. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/volcengine/DescribeRegionsFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/volcengine-java --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
