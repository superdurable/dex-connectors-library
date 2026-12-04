# Qince connector

Qince (勤策) is operated by [南京掌控网络科技有限公司](https://qince.com/p-faq-1743.html). Its official [OpenAPI signing specification](https://api.qince.com/SERVER/sys/api_introduction.html), [organization query contract](https://api.qince.com/SERVER/sysapp/organization.html), [activation guide](https://api.qince.com/SERVER/sys/introduction.html), and [region discovery guide](https://api.qince.com/SERVER/sys/help.html) document this Query. The connector sends `POST /api/organization/v1/queryOrganization/{openid}/{timestamp}/{digest}/{msg_id}` with body `{}` and the documented MD5 signature over `body|appkey|timestamp`. It returns department ID, code, name, and active status only; employee and customer records are not requested.

## Connection

The enterprise administrator enables OpenAPI under **系统管理 > 集成管理 > API管理**, or asks the account manager for the 19-character OpenID and 18-character secret AppKey. Enter them as `open_id` and `app_key` in Dex Web Connections. In Qince WEB, search **API授权**, scan its QR code with the administrator's mobile app, and copy the displayed HTTPS OpenAPI origin to `baseUrl`. It may include a region, such as `https://openapi.region2.qince.com`. The connector accepts only official `openapi.*.qince.com` HTTPS origins. Leave timeout and response-size limit blank for the displayed defaults.

`listDepartments` takes no input and requests the organization directory. It selects `listed` for a valid response, `providerRejected` for a definite denial, `invalidResponse` for malformed or oversized data, and retries rate limits, temporary server failures, and transport interruptions. The response is bounded to the configured byte limit. The documented response_data may be a JSON string or an array; both forms are accepted. A response that echoes the signing key in a department field selects `invalidResponse`. No personnel details enter Flow results.

## Example

The [Python department catalog Flow](python/examples/list_departments/) also runs against a real Dex Worker and Client with a synthetic provider response.

The [department catalog Flow](go/examples/department-catalog/) is a runnable Worker with static Dex connection name `qince`. Its mock uses synthetic department metadata and is verified against a real Dex Worker and Client. Live OpenAPI activation, region selection, and department data remain unverified until an authorized enterprise connection is configured.

The [TypeScript package](typescript/) implements signed `listDepartments` and replays Go provider scenarios. Its [runnable Dex Flow](typescript/examples/basic/) persists department metadata through a Worker and Client. Live Qince authorization remains unverified.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/qince/DepartmentDirectoryWorker.java) and [Rust Worker](rust/examples/list_departments.rs) serve the department directory Flow on the static `qince` connection. Both sign each request with a fresh timestamp and message ID. Both accept array and JSON-string forms of the returned directory.

From `java/`, set `QINCE_BASE_URL` and `QINCE_OPEN_ID` to the origin and OpenID from the Connection section. Provide `QINCE_APP_KEY` through the Worker's secret environment. Run `./gradlew departmentDirectoryWorker`. Applications with a loaded Dex project can use `DepartmentDirectory.fromProject(project, "qince")` to resolve the configured settings and credentials for this operation.

From `rust/`, run `cargo run --example list_departments` in the configured Dex project environment. The Worker loads the named connection and resolves signing credentials for each attempt.

With `DEX_FLOW_SERVICE_ADDRESS` pointing to a running Dex service, run `./gradlew test dexDevTest` and `cargo test --all-targets --locked` in their respective package directories. These replay the Go fixtures and run each Worker through a provider retry using synthetic credentials. Generate and lint the example graphs from the connector directory:

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/qince/DepartmentDirectoryWorker.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/qince-java
dexcli visualize rust/examples/list_departments.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/qince-rust
```

The Java and Rust FDG analyzers report the imported SDK `QueryStep` as unresolved. Java also reports its completion Step as unreachable. The Worker integration tests execute the `listed` branch and verify its returned department.
