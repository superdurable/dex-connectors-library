# Onebound 1688 product search

This connector searches public 1688 product listings through [Onebound's documented `item_search` API](https://open.onebound.cn/help/api/1688.item_search.html). Onebound's official footer identifies 新余市万邦科技有限公司 as its operating company. The Query returns only product ID, title, displayed price, and public detail URL, plus page and total. It drops seller identity, request echoes, API information, and the rest of the provider payload.

`SearchProducts` sends `GET https://api-gw.onebound.cn/1688/item_search/` with keyword, one-based page, a fixed 40-item page size, key, dateline, and MD5 signature. The [official signing example](https://open.onebound.cn/help/demo/sdk/demo-sign.php) signs sorted parameter names and values with the MD5-normalized API secret. The secret is never transmitted; the key is transmitted in the HTTPS query because Onebound requires it there. The connector disables redirects and keeps the full URL, key, secret, and provider body out of failures, receipts, and results. The official signing example uses an HTTP gateway, but the product contract provides an HTTPS gateway; this connector requires HTTPS in production.

Onebound documents that both results and empty searches are billed. The `billedOperation` retry policy caps transient failures at three attempts within one minute. Provider codes `2000` (no result) and `0000` are successful `listed` outcomes; temporary error codes and 429/5xx retry; definite plan, quota, credential, and input failures select optional branches. This is a search data service; confirm API access, request frequency, and charges in your Onebound account before running live calls.

The [runnable Dex Flow](go/examples/product-search/README.md) shows connection setup and typed output. The [official Onebound site logo](https://www.onebound.cn/wp-content/themes/cross-apple/assets/images/logo.png) is embedded without alteration in `logo.svg`. Production authorization, signature acceptance, and live response variants remain unverified because no provider credentials were available.

## Python

The `dex-connector-onebound` Python package implements `searchProducts` with the same signed request and provider decisions as Go. See [its runnable Flow](python/examples/product_search/). Live provider authorization has not been verified.

## Java and Rust Workers

The [Java Worker](java/examples/io/superdurable/dexconnectors/onebound/ProductDirectoryWorker.java) and [Rust Worker](rust/examples/search_products.rs) register `JavaOneboundProductDirectory` and `RustOneboundProductDirectory` with the static `onebound` connection. The Java example uses the hosted Dex project snapshot and the Worker's AWS region and credentials. Rust also supports the local Dex Web connections file selected by `DEX_CONNECTOR_CONFIG_FILE`.

From `java/`, run `./gradlew productDirectoryWorker`. From `rust/`, run `cargo run --example search_products`. Set `DEX_FLOW_SERVICE_ADDRESS` for the running Dex server. Start either Flow with `{"keyword":"gloves","pageNumber":2}`. If a product field would expose the application key or signing secret, the query selects `defect` and the example Flow fails.

From the connector directory, generate and lint the Flow Definition Graphs.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/onebound/ProductDirectoryWorker.java --language java --schema-version 2.0 --lint app --open=false
dexcli visualize rust/examples/search_products.rs --language rust --schema-version 2.0 --lint app --open=false
```
