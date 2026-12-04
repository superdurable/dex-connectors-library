# Bilibili connector

The Go `getAuthorizedUser` Query reads the authorized Bilibili account's nickname and application-scoped `open_id` from the [official Open Platform endpoint](https://open.bilibili.com/doc/4/feb66f99-7d87-c206-00e7-d84164cd701c). It does not request arbitrary user IDs or video data. The API response includes an avatar URL, which Bilibili says must be cached before use; this connector omits it.

## Connect

At the [Bilibili Open Platform](https://open.bilibili.com), complete developer registration and open **管理中心 → 应用管理**. Create or select an application, copy `client_id` and secret `app_secret`, and request the `USER_INFO` capability. The account owner must authorize that capability. Enter the resulting OAuth2 access token in Dex Web Connections as a secret; refresh it through the application's authorization flow before expiry. Bilibili's [account authorization docs](https://open.bilibili.com/doc/4) explain the flow and permissions. Leave transport settings blank for their displayed defaults.

The [signature contract](https://open.bilibili.com/doc/4/8673959e-f7bb-56e6-6e68-d225f971b81b) requires HMAC-SHA256 over six ordered `x-bili-*` headers, a per-request nonce, and an MD5 of the empty GET body. The connector signs each request and sends the token only over HTTPS. HTTP 429, HTTP 5xx, and documented busy/rate-limit codes retry. Definite authorization or provider errors select optional `providerRejected`; malformed or oversized responses select optional `invalidResponse`. The example leaves optional branches unwired, so those outcomes fail the Flow. The official docs list rate-limit codes but no universal per-app numeric quota; check the application's approved limits in the portal.

The runnable Flow is in [`go/examples/authorized-user`](go/examples/authorized-user). Provider tests cover signing and response classifications. Live USER_INFO approval, OAuth2 authorization, and production account data remain unverified without user-controlled credentials.

The [Python package](python/README.md) implements the same Query with Go-recorded conformance and a [runnable Flow](python/examples/authorized_user/README.md).

The [TypeScript package](typescript/README.md) includes a [runnable Flow](typescript/examples/authorized-user/README.md) and Go-recorded conformance replay.

## Java and Rust

Both Workers run `getAuthorizedUser` on the static `bilibili` connection. Start the Flow with a unique ID and `{}`. The result contains the application-scoped `openID` and the user's public `name`.

- The [Java Worker](java/examples/io/superdurable/dexconnectors/bilibili/AccountIdentityWorker.java) reads `BILIBILI_CLIENT_ID`, `BILIBILI_APP_SECRET`, and `BILIBILI_ACCESS_TOKEN` from its environment. Run `./gradlew accountIdentityWorker` from `java/` and start `JavaBilibiliAccountIdentity`. Applications using a loaded Dex project can bind the same connection with `AccountIdentity.fromProject(project, "bilibili")`.
- The [Rust Worker](rust/examples/get_authorized_user.rs) loads the named connection from the Dex Web project environment. Run `cargo run --example get_authorized_user` from `rust/` and start `RustBilibiliAccountIdentity`.

Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service. Run `./gradlew test dexDevTest` from `java/` and `cargo test --all-targets` from `rust/` to replay the Go-recorded provider exchanges and exercise both Workers against a local signed-request endpoint.

Generate the Flow Definition Graphs from the connector directory.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/bilibili/AccountIdentityWorker.java --language java --schema-version 2.0 --lint app --json --out /tmp/bilibili-java --open=false
dexcli visualize rust/examples/get_authorized_user.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/bilibili-rust --open=false
```

Dex CLI v1.48.0 reports `step_type_unresolved` for the SDK Query Step and omits the `found` transition in both native graphs. The Worker tests exercise that transition and verify the returned profile. Provider authorization and account access still require verification against a live provider account.
