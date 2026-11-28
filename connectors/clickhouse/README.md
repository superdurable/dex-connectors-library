# ClickHouse connector

Go, Python, TypeScript, Java, and Rust provide three read-only Queries. Each returns at most 100 items and checks the 101st row to set `hasMore`.

| Query | Start input | Order |
| --- | --- | --- |
| `listDatabases` | Empty object | Database name |
| `listTables` | Database name | Table name |
| `listColumns` | Database and table names | Column position, with the ClickHouse type for each column |

The Queries read ClickHouse system tables over HTTP. They bind database and table names as typed parameters in connector-owned SQL.

## Connection

In [ClickHouse Cloud](https://clickhouse.cloud), open **Services > your service > Connect > HTTPS**. Set `baseUrl` to that service's HTTPS HTTP endpoint, including its port (commonly 8443). For self-hosted ClickHouse, ask your administrator for the HTTPS HTTP endpoint. Keep credentials, path, query and database out of this URL.

Enter the database `username` and secret `password` shown for the connection. The user needs permission to read `system.databases`, `system.tables`, and `system.columns`. Dex sends credentials as `X-ClickHouse-User` and `X-ClickHouse-Key`; neither appears in Flow input or Results. Leave `timeout` and `maxResponseBytes` blank for their displayed defaults. In the ClickHouse SQL console, use `SHOW DATABASES` and `SHOW TABLES` to find exact non-secret names to pass as `database` and `table`; blank is invalid.

See the [HTTP interface](https://clickhouse.com/docs/concepts/features/interfaces/http), [system.databases](https://clickhouse.com/docs/operations/system-tables/databases), [system.tables](https://clickhouse.com/docs/operations/system-tables/tables), and [system.columns](https://clickhouse.com/docs/operations/system-tables/columns) documentation.

## Runnable Flows

The [Go table inspection Flow](go/examples/table-inspection/README.md) reads databases before listing tables. [Python](python/examples/table_inspection/README.md), [TypeScript](typescript/examples/table-inspection/README.md), [Java](java/README.md), and [Rust](rust/README.md) include a Flow for each query. All use the static `clickhouse` connection. The Go-recorded scenarios exercise ordered pages, bound query parameters, response limits, credential errors and retries.
