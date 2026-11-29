# Douyin connector for Java

The [daily activity Flow](examples/io/superdurable/dexconnectors/douyin/GetBehaviorSummaryFlow.java) reads active, new and total users, openings and shares for a completed mini app reporting day. Enter a date in `YYYY-MM-DD` format within the past 90 days. Yesterday becomes available at 10:00 China Standard Time.

Configure the [Douyin connection](../README.md) in Dex Web under the name `douyin`. Each attempt resolves the application key and secret. The Worker exchanges them for a short-lived token and returns the five 64-bit counts on the `found` branch.

## Run and verify

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. Run these commands from this directory. The tests replay Go recordings and verify token renewal, a 503 retry and persisted 64-bit counts through a real Dex Worker and local HTTP provider.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the connection configured in the project, start the Worker.

```sh
./gradlew --include-build ../../../sdkjava douyinWorker
```

Generate and lint the FDG 2.0 graph.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/douyin/GetBehaviorSummaryFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/douyin-java-summary
```

The single-file analyzer cannot resolve the external Query Step’s branch targets. The Worker test exercises the transition to completion.
