# ClickHouse Java connector

From this directory, set `CLICKHOUSE_BASE_URL`, `CLICKHOUSE_USERNAME`, and `CLICKHOUSE_PASSWORD` in the Worker environment. Run `./gradlew clickHouseWorker` to serve all three Flows. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service. The [connection guide](../README.md) describes the endpoint and required database privileges.

| Flow type | Start input | Source |
| --- | --- | --- |
| `JavaClickHouseListDatabases` | `{}` | [Example](examples/io/superdurable/dexconnectors/clickhouse/ListDatabasesFlow.java) |
| `JavaClickHouseListTables` | `{"database": "analytics"}` | [Example](examples/io/superdurable/dexconnectors/clickhouse/ListTablesFlow.java) |
| `JavaClickHouseListColumns` | `{"database": "analytics", "table": "events"}` | [Example](examples/io/superdurable/dexconnectors/clickhouse/ListColumnsFlow.java) |

Each Flow completes on `listed`. Other branches fail the Flow when selected. With Dex running, use `./gradlew test dexDevTest` for provider replay and example retries.
