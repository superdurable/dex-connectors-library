# Guance connector

This connector reads one page of [Guance dashboard metadata](https://docs.guance.com/en/open-api/board/list/) through `GET https://openapi.guance.com/api/v1/dashboards/list`. It returns only dashboard UUIDs and names plus pagination. The provider also returns chart layout and user information; the connector excludes both from durable output.

Create a secret API Key in the target workspace at **管理 > API Key 管理 > 新建 Key**, selecting a role with dashboard read permission. The [official API Key guide](https://docs.guance.com/management/api-key/) says only an administrator or Owner can create a key, and the key determines its workspace. Copy the Key (密钥), not Key ID, into Dex Web Connections. The connector sends it in `DF-API-KEY` and never places it in a URL or Flow result. The fixed endpoint is Guance's Alibaba Cloud SaaS node; other nodes require a future configuration design.

The [runnable Flow](go/examples/list-dashboards-page/README.md) uses the static `guance` connection. Real API Key authorization and Dex Web form interaction remain unverified.

The [Python package](python/README.md) includes a [runnable Dex Flow](python/examples/dashboard_page/README.md) and replays the Go-recorded provider scenarios. Live provider authorization remains unverified without user-controlled credentials.

The [TypeScript package](typescript/README.md) includes a [runnable Dex Flow](typescript/examples/basic/README.md) and replays the Go-recorded provider scenarios. Live provider authorization remains unverified without user-controlled credentials.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/guance/DashboardDirectoryWorker.java) and [Rust Worker](rust/examples/list_dashboards_page.rs) read the static `guance` connection from the Dex project. Configure its API key in Dex Web Connections. Both Workers expose the `listDashboardsPage` query. Zeros select page one and ten dashboards. The result includes the page index, page size and total reported by Guance.

The Java example reads a hosted Dex project snapshot from versioned S3 using the Worker's AWS region and credential chain. The Rust example also accepts a local Dex Web connections file through `DEX_CONNECTOR_CONFIG_FILE`.

Run `./gradlew dashboardDirectoryWorker` from `java/` or `cargo run --example list_dashboards_page` from `rust/`. The registered Flow types are `JavaGuanceDashboardDirectory` and `RustGuanceDashboardDirectory`.

Generate each Flow Definition Graph from this connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/guance/DashboardDirectoryWorker.java --language java --schema-version 2.0 --lint app --open=false
dexcli visualize rust/examples/list_dashboards_page.rs --language rust --schema-version 2.0 --lint app --open=false
```
