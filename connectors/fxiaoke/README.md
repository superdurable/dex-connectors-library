# FXiaoke CRM connector

This connector lists [CRM object metadata](https://developer.fxiaoke.com/openapi_v2/common/system/object-describe/list.html) through FXiaoke OpenAPI. It returns only object API names, display names, and active flags. It does not read customer, contact, or employee records. The provider's list endpoint uses POST as a read operation.

The connector exchanges the enterprise app's AppId, APPSecret, and permanent authorization code for a short-lived access token. It caches the token in memory, serializes exchanges, and refreshes before expiry as required by the [client credentials guide](https://developer.fxiaoke.com/openapi_v2/start/auth/app-info.html). Neither credentials nor the token enter Flow data, receipts, or logs. The employee ID supplies the CRM permission context. FXiaoke may require an OpenAPI quota and an outbound IP allowlist.

Set up an enterprise app in [FXiaoke](https://www.fxiaoke.com/) under **管理后台 > 应用列表 > 新建企业自建应用**. Enable **开发模式**, copy the AppId, APPSecret, and 永久授权码, restrict **CRM接口查询权限设置**, and add the Dex Worker's outbound IP to **白名单ip**. Select a service employee in **CRM > 人员** and copy its **账号信息 > 员工ID**. Choose the [OpenAPI host](https://developer.fxiaoke.com/openapi_v2/start/guide/cloud.html) matching your login cloud. The [Go example](go/examples/list-object-metadata/README.md) and [Python example](python/examples/list_object_metadata/README.md) uses a static `fxiaoke` connection.

Real FXiaoke authorization and Dex Web form interaction remain unverified; provider tests use a local fake.

The [TypeScript package](typescript/) exposes `listObjectMetadata`, replays all Go-recorded provider scenarios, and includes a runnable real Dex Worker/Client example.

## Java and Rust

The Java and Rust Workers run `listObjectMetadata` on the named `fxiaoke` connection. The integration tests exercise an expired token, a replacement token, and a subsequent HTTP 503 through real Dex retries. They verify that the replacement token is reused, each request receives a fresh trace ID, and localized object names and inactive objects survive the Flow transition. [Java example](java/README.md) · [Rust example](rust/README.md)
