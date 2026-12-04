# TDengine Cloud connector

This connector lists accessible database metadata through TDengine Cloud's documented [REST API](https://docs.tdengine.com/cloud/programming/client-libraries/rest-api/). It posts only the fixed statement `select name, ntables, status from information_schema.ins_databases;` to `/rest/sql`; Flow callers cannot supply SQL. Results contain the database name, table count, and status. Provider descriptions, tokens, and URLs are excluded from outputs, receipts, and failures.

In [TDengine Cloud](https://cloud.tdengine.com/), select an instance and open **Programming → REST API** to obtain its HTTPS Cloud URL and per-user, per-instance Cloud Token. Enter the URL's origin and the token in the Dex Web connection. The token travels in the provider-documented `token` query parameter over HTTPS. Redirects are disabled so it cannot be forwarded to another host. Use a token with only the database privileges needed for this metadata query.

The runnable [list-databases Flow](go/examples/list-databases/README.md) uses the generated operation-specific Step and static `taosdata` connection. Transient HTTP/transport failures retry under Dex's default one-hour retry budget; definite provider rejections select the optional `providerRejected` branch. Real TDengine Cloud authorization and result shapes remain to be verified with a user-controlled connection.

## Language support

All five packages implement `listDatabases`. The input is an empty object and the successful `listed` branch returns databases in provider order. A database name longer than 256 UTF-8 bytes, a status longer than 64 bytes, or a value containing the submitted token or instance origin selects `invalidResponse`.

| Language | Runnable example |
| --- | --- |
| Go | [List databases](go/examples/list-databases/README.md) |
| Python | [List databases](python/examples/list_databases/) |
| TypeScript | [List databases](typescript/examples/basic/) |
| Java | [ListDatabasesFlow](java/examples/io/superdurable/dexconnectors/taosdata/ListDatabasesFlow.java) |
| Rust | [list_databases](rust/examples/list_databases.rs) |

### Running Java and Rust

Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex service. From `java/`, supply the instance origin and token through the Worker's `TDENGINE_CLOUD_URL` and `TDENGINE_CLOUD_TOKEN` environment variables and run `./gradlew tDengineWorker`. Applications with a loaded Dex project can use `TDengineClient.fromProject(project, "taosdata")`. From `rust/`, configure the named project connection and run `cargo run --example list_databases`. Start `JavaTDengineListDatabases` or `RustTDengineListDatabases` with a unique Flow ID and `{}`.

From the package directories, run `./gradlew test dexDevTest` or `cargo test --locked --all-targets` to replay the Go scenarios and check retries through a real Dex Worker using a synthetic provider. Generate the graphs from the connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/taosdata/ListDatabasesFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/tdengine-java --open=false
dexcli visualize rust/examples/list_databases.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/tdengine-rust --open=false
```
