# WxPusher subscriber count

`GetSubscriberCount` reads `data.total` from WxPusher's [official user-list V2 API](https://wxpusher.zjiecode.com/docs/). It asks for page 1 with page size 1, discards the user record, and returns only the total number of subscription records. One person may subscribe to multiple applications or topics and therefore appear more than once. The official documentation identifies WxPusher as a service of 四川思明今创科技有限公司.

The application token is sent in the provider's documented HTTPS query parameter. The client does not follow redirects; errors, results, and receipts never include the token or URL. HTTP 429, 408, 5xx, and transport failures retry. Definite rejections take an optional branch. Responses are bounded to 64 KiB.

The [runnable Dex Flow](go/examples/subscriber-count/README.md) uses a static connection, typed result, strict FDG and mock-backed real Dex integration. Live application authorization and production responses remain unverified. The logo comes from the [official WxPusher GitHub organization](https://github.com/wxpusher).

Python v0.1.0: [package and runnable example](python/README.md).

## TypeScript

`@superdurable/connector-wxpusher` provides `getSubscriberCount` and a runnable Dex Flow in `typescript/examples/basic/`. Its conformance suite replays the Go-recorded provider scenarios.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/wxpusher/SubscriberCountWorker.java) and [Rust Worker](rust/examples/get_subscriber_count.rs) run `getSubscriberCount` on the static `wxpusher` connection. The query requests one subscriber record and persists only the subscription count. Both packages preserve nonnegative signed 64-bit counters. TypeScript returns counters within the JavaScript safe-integer range.

From `java/`, supply `WXPUSHER_APP_TOKEN` through the Worker's secret environment and run `./gradlew subscriberCountWorker`. A Java application with a loaded Dex project can use `SubscriberCount.fromProject(project, "wxpusher")` to resolve the connection settings and credentials. From `rust/`, run `cargo run --example get_subscriber_count` in the configured Dex project environment.

Point `DEX_FLOW_SERVICE_ADDRESS` at a running Dex service. Run `./gradlew test dexDevTest` and `cargo test --all-targets --locked` from their respective package directories to replay the Go scenarios and exercise provider retries with a real Worker. Generate both FDG 2.0 graphs from the connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/wxpusher/SubscriberCountWorker.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/wxpusher-java
dexcli visualize rust/examples/get_subscriber_count.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/wxpusher-rust
```

The Java and Rust graph analyzers report the imported SDK `QueryStep` as unresolved. Java also flags its completion Step as unreachable. The Worker tests execute that transition and verify the persisted counters.
