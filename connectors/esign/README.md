# eSign connector

This connector reads one existing [eSign V3 signing flow](https://open.esign.cn/doc/opendoc/pdf-sign3/xxk4q6) through `GET https://openapi.esign.cn/v3/sign-flow/{signFlowId}/detail`. It returns only the requested flow ID and numeric `signFlowStatus`. Signing documents, contract content, and signer details from the provider response are discarded.

Create or select an application in the [eSign developer console](https://open.esign.cn/my-apps/home) under **正式服务 > 应用管理 > 我的应用**. Copy its AppID and AppSecret into Dex Web Connections. The connector uses [HmacSHA256 signature authentication](https://open.esign.cn/doc/opendoc/dev-guide3/tggw2e); AppSecret is a secret and must never be placed in Flow input. Production requests use eSign's fixed HTTPS OpenAPI host. Use an existing `signFlowId` from your signing workflow. An empty ID is invalid.

The [eSign API service plans](https://open.esign.cn/prices) are paid. The status endpoint's documentation does not identify a separate per-request charge; confirm your application's access and plan entitlements with eSign. Live eSign credentials are required to verify authorization and current status values. The checked-in [Go Flow example](go/examples/get-sign-flow-status/) uses the generated mock by default. The [Python Flow example](python/examples/get_sign_flow_status/) verifies signed requests, retry, and filtered output through a real Dex Worker and Client; its package replays Go-recorded provider scenarios.

The [TypeScript package](typescript/README.md) implements `getSignFlowStatus` and includes a [runnable Dex Flow](typescript/examples/basic/README.md). Its local provider scenarios replay the Go contract; live eSign credentials remain unverified.

The [Java Worker](java/README.md) and [Rust Worker](rust/README.md) read the numeric status of an existing signing flow.
