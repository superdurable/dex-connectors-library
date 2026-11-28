# iP138 connector

This connector reads [iP138 token usage](https://user.ip138.com/ip/doc/) with `GET https://api.ip138.com/status/`. It returns current-hour requests (`reqs`), purchased hourly calls (`hour`), and package quota (`package`) without querying an IP address. iP138 is operated by [Xiamen Manyou Technology Co., Ltd.](https://user.ip138.com/contact/).

Register at [iP138](https://user.ip138.com/), open iP查询 > 在线API申请, and obtain the secret IP lookup token that iP138 supplies after application or purchase. The official docs do not specify the account page where the delivered token appears; contact iP138 if it is not in your order details. Save it in Dex Web Connections. The provider requires it in the HTTPS query string, so the connector disables redirects and excludes the URL, token, raw message, and unrelated fields from results, receipts, and failures.

Run the [example Flow](go/examples/get-token-usage/) with the generated mock or a user-controlled connection. The provider says HTTP 202 may indicate an invalid token, depleted balance, or malformed input; it is treated as a terminal rejection.

The [Python package](python/) implements `getTokenUsage` and replays the Go-recorded provider scenarios. Its checked-in Flow tests retry and persistence against a real Dex Worker and Client.

The [TypeScript package](typescript/) implements the same Query and Go-recorded scenarios. Its runnable Flow tests retry and persistence against a real Dex Worker and Client.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/ip138/TokenUsageWorker.java) and [Rust Worker](rust/examples/get_token_usage.rs) run `getTokenUsage` on the static `ip138` connection. The query returns the current-hour request count, hourly allowance, and package quota. Both packages preserve nonnegative signed 64-bit counters. TypeScript returns counters within the JavaScript safe-integer range.

From `java/`, supply `IP138_TOKEN` through the Worker's secret environment and run `./gradlew tokenUsageWorker`. A Java application with a loaded Dex project can use `TokenUsage.fromProject(project, "ip138")` to resolve the connection settings and credentials. From `rust/`, run `cargo run --example get_token_usage` in the configured Dex project environment.

Point `DEX_FLOW_SERVICE_ADDRESS` at a running Dex service. Run `./gradlew test dexDevTest` and `cargo test --all-targets --locked` from their respective package directories to replay the Go scenarios and exercise provider retries with a real Worker. Generate both FDG 2.0 graphs from the connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/ip138/TokenUsageWorker.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/ip138-java
dexcli visualize rust/examples/get_token_usage.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/ip138-rust
```

The Java and Rust graph analyzers report the imported SDK `QueryStep` as unresolved. Java also flags its completion Step as unreachable. The Worker tests execute that transition and verify the persisted counters.
