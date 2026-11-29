# Jinshuju connector

This connector reads a page of [Jinshuju forms](https://open.jinshuju.net/api_v1/endpoints/get_forms/) through `GET https://jinshuju.net/api/v1/forms`. It returns only form names, form tokens, total/count, and the next-page cursor. The provider response also includes creator names, tags, and timestamps; this connector omits them and never requests submissions.

Jinshuju API v1 uses an Access Token in `Authorization: Bearer <token>`. Create a personal token at **avatar > 个人中心 > API > 个人 Access Token > 创建 Token**, or an enterprise-wide token at **系统设置 > 企业 API > 企业 Access Token > 创建 Token** if your enterprise plan needs all forms. The token is shown once; copy it into Dex Web Connections without `Bearer`. The [official authentication guide](https://open.jinshuju.net/api_v1/authentication/) explains scope and revocation. The [runnable Flow](go/examples/list-forms-page/README.md) uses the static `jinshuju` connection.

Real Access Token authorization and Dex Web form interaction remain unverified.

The [TypeScript runnable Flow](typescript/examples/basic/README.md) uses the same provider contract and Go-recorded conformance scenarios.

The [Python package](python/) mirrors the Go Query and includes a [runnable Dex Worker/Client Flow](python/examples/forms_page/) and Go scenario replay. Real provider credentials and live API behavior remain unverified.

## Java and Rust

The [Java Worker](java/examples/io/superdurable/dexconnectors/jinshuju/FormDirectoryWorker.java) and [Rust Worker](rust/examples/list_forms_page.rs) expose `listFormsPage` on the named Dex Web connection `jinshuju`. Both resolve connection credentials on every provider attempt. Set the input field `next` to an empty string for the first page, then use the returned cursor for subsequent pages. If provider metadata includes a connection credential, the Step selects `defect` and omits that metadata from its result.

With Dex running and the project connection configured, run `./gradlew formDirectoryWorker` from `java/` or `cargo run --example list_forms_page` from `rust/`. The Flow types are `JavaJinshujuFormDirectory` and `RustJinshujuFormDirectory`. Both Workers read `DEX_FLOW_SERVICE_ADDRESS`.

Generate the FDG 2.0 graphs from the connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/jinshuju/FormDirectoryWorker.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/jinshuju-java
dexcli visualize rust/examples/list_forms_page.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/jinshuju-rust
```

The current Dex CLI validates both graphs and reports an unresolved SDK Query Step. The Java graph also reports an unresolved start input and an unreachable completion Step. The Worker integration tests exercise the transition from the Query to completion.
