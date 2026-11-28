# ClickHouse Rust connector

Configure the named `clickhouse` connection in Dex Web and supply its project environment to the Worker. From this directory, run `cargo run --example list_databases`, `cargo run --example list_tables`, or `cargo run --example list_columns` for the corresponding Flow. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service. The [connection guide](../README.md) describes the endpoint and required database privileges.

| Flow type | Start input | Source |
| --- | --- | --- |
| `RustClickHouseListDatabases` | `{}` | [Example](examples/list_databases.rs) |
| `RustClickHouseListTables` | `{"database": "analytics"}` | [Example](examples/list_tables.rs) |
| `RustClickHouseListColumns` | `{"database": "analytics", "table": "events"}` | [Example](examples/list_columns.rs) |

Each Flow completes on `listed`. Other branches fail the Flow when selected. With Dex running, use `cargo test --all-targets --locked` for provider replay and example retries.
