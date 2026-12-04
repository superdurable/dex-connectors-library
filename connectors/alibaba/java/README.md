# Alibaba Java connector

The [ECS regions Flow](examples/io/superdurable/dexconnectors/alibaba/DescribeRegionsFlow.java) calls `describeRegions` on the `alibaba` connection. Pass `{}` to read region IDs, localized names, endpoints and availability, including sold-out regions. Each request uses ACS3-HMAC-SHA256 with a fresh nonce. Follow the [connection guide](../README.md) to configure the access key ID and signing secret. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The example Worker reads `ALIBABA_ACCESS_KEY_ID` and `ALIBABA_ACCESS_KEY_SECRET` from its environment. `ALIBABA_BASE_URL` selects an optional trusted API endpoint. Applications with a loaded project can use `AlibabaClient.fromProject(project, "alibaba")` to resolve credentials at call time.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" alibabaWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

Start `JavaAlibabaDescribeRegions` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned region list. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/alibaba/DescribeRegionsFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/alibaba-java --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The visualizer also cannot infer a form for the parameterless Java input. Start the Flow with `{}`. The Worker test exercises this transition.
