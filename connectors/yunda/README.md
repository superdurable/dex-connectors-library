# Yunda Express connector

`GetWaybillBalance` reads the remaining free and paid ordinary electronic waybills in a Yunda Baima account. The connector signs a JSON request with the application secret and returns only the two counts.

Create an application at [Yunda Open Platform](https://open.yundaex.com/) and get its app-key and app-secret. Your cooperating Yunda outlet supplies the Baima partner_id and integration secret. Enter all four values in a Dex Web Connection named `yunda`; the two secrets and identifiers are stored as secret fields. The operation has no input and uses the `common` waybill type.

Yunda's [authentication rules](https://yundaex.apifox.cn/doc-345775) and [balance API](https://yundaex.apifox.cn/api-7039547) define the request and response. The checked-in [runnable Flow](go/examples/get-waybill-balance/) uses a real Dex Worker with a mock by default. Live Yunda authorization and Baima balance behavior remain unverified.

## Python

The `python/` package provides the `getWaybillBalance` Query. Run its checked-in example from `python/examples/`.

The [TypeScript package](typescript/README.md) implements `getWaybillBalance` with a [runnable Dex Flow](typescript/examples/waybill-balance/README.md). Its provider scenarios replay the Go-recorded contract; live authorization remains unverified without user-controlled credentials.

The [Java Worker](java/) and [Rust Worker](rust/) query the ordinary Baima waybill balance on the static `yunda` connection. Both resolve the current credentials on each attempt and return the free and paid counts.

All language packages sign the UTF-8 request body, including the provider-compatible JSON escaping for partner IDs and Baima secrets.
