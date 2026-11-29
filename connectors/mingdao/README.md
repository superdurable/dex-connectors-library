# Mingdao HAP connector

This connector lists the worksheets in one Mingdao HAP application through the [official API V3 worksheet list](https://apidoc.mingdao.com/application_v3/appkey-sign/zh-Hans/). The provider uses a POST request for this read-only query. The result includes only worksheet IDs and names; remarks and row records are discarded. API keys and provider error bodies never enter Flow output, receipts, Attributes, or logs.

For Mingdao SaaS, the endpoint is fixed at `https://api.mingdao.com/v3/app/worksheets/list`. This first connector does not support private deployment hosts. In [Mingdao HAP](https://www.mingdao.com/), an application administrator opens the application's menu → **API开发文档** → **授权管理** → **新建授权密钥**, grants only the needed worksheet metadata access, and copies AppKey and Sign into Dex Web Connections. The [official API overview](https://help.mingdao.com/api/introduction/) documents this path and permission scope. Rotate or revoke the pair from the same authorization page.

The [runnable Flow](go/examples/list-worksheets/README.md) uses the static `mingdao` connection and an operation-specific Step. Real Mingdao authorization and Dex Web form interaction remain unverified.

The [Python listWorksheets example](python/examples/) provides a runnable Dex Worker and local conformance replay.

The [TypeScript listWorksheets example](typescript/examples/basic/) runs a Dex Worker and Client, with Go-recorded provider scenarios replayed by the package tests.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/mingdao/WorksheetDirectoryWorker.java) and [Rust Worker](rust/examples/list_worksheets.rs) expose `listWorksheets` on the named Dex Web connection `mingdao`. Both resolve connection credentials on every provider attempt. The Flow starts with an empty object and returns worksheet IDs and names. If provider metadata includes a connection credential, the Step selects `defect` and omits that metadata from its result.

With Dex running and the project connection configured, run `./gradlew worksheetDirectoryWorker` from `java/` or `cargo run --example list_worksheets` from `rust/`. The Flow types are `JavaMingdaoWorksheetDirectory` and `RustMingdaoWorksheetDirectory`. Both Workers read `DEX_FLOW_SERVICE_ADDRESS`.

Generate the FDG 2.0 graphs from the connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/mingdao/WorksheetDirectoryWorker.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/mingdao-java
dexcli visualize rust/examples/list_worksheets.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/mingdao-rust
```

The current Dex CLI validates both graphs and reports an unresolved SDK Query Step. The Java graph also reports an unresolved start input and an unreachable completion Step. The Worker integration tests exercise the transition from the Query to completion.
