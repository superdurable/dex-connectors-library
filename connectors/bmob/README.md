# Bmob class object count

The Go connector runs a read-only count for one class in a Bmob application. The [official REST reference](https://doc.bmobapp.com/data/restful/develop_doc/) documents `GET /1/classes/<TableName>?count=1&limit=0`, returning `{"results":[],"count":N}`. The connector discards the response body after decoding this exact shape and outputs only the count. It never requests business record fields, user records, or a Master Key.

An application-specific HTTPS API domain is required. The [domain guide](https://doc.bmobapp.com/other/domain/) locates it in **控制台 > 应用设置 > 域名管理 > API域名**. The [quick start](https://doc.bmobapp.com/data/restful/) locates Application ID and REST API Key in **设置 > 应用密钥**. The connector sends both only as HTTPS headers and keeps them in Dex credentials. Bmob's [REST error reference](https://doc.bmobapp.com/other/error_code/) defines 401 as unauthorized, 500 as temporary server failure, and class errors as 400/404.

See the [runnable Dex Flow](go/examples/class-object-count/README.md). Mock tests do not verify a live application's domain, credentials, class permissions, or count response.

The [Python package](python/README.md) implements the same class count Query and replays the Go-recorded provider scenarios. Its runnable Dex Flow uses the same static `bmob` connection.

The [TypeScript package](typescript/README.md) includes a [runnable Flow](typescript/examples/class-count/README.md) and Go-recorded conformance replay.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/bmob/ClassCountWorker.java) and [Rust Worker](rust/examples/count_class_objects.rs) run `countClassObjects` on the static `bmob` connection. The query validates the class name before resolving credentials and returns the object count. Java and Rust preserve nonnegative signed 64-bit counters. TypeScript supports counts up to `Number.MAX_SAFE_INTEGER`.

From `java/`, set `BMOB_BASE_URL` to the application origin and supply `BMOB_APPLICATION_ID` and `BMOB_REST_API_KEY` through the Worker environment and run `./gradlew classCountWorker`. Applications with a loaded Dex project can use `ClassCount.fromProject(project, "bmob")`. From `rust/`, run `cargo run --example count_class_objects` with the named Dex Web connection configured.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From the respective package directories, `./gradlew test dexDevTest` and `cargo test --all-targets --locked` replay the Go recordings and exercise provider retries with a real Worker. From the connector directory, generate the FDG 2.0 graphs with these commands.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/bmob/ClassCountWorker.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/bmob-java
dexcli visualize rust/examples/count_class_objects.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/bmob-rust
```
