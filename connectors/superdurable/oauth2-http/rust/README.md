# OAuth 2.0 HTTP for Rust

Use the Dex project connection named `oauth2-http-api`. Its API base URL,
OAuth endpoints, scopes, and credentials come from the project connection
described in the [connector guide](../README.md).

| Runnable Flow | Input | Behavior |
| --- | --- | --- |
| [Read an API resource](examples/send_request.rs) | A `path` starting with one slash, such as `/userinfo` | GET under the configured API base URL, returning a bounded, credential-redacted response |
| [Send one non-idempotent POST](examples/post_non_idempotent.rs) | A `path` and a UTF-8 `body` | Retries a confirmed deferral, such as HTTP 503. An unconfirmed send selects `uncertain` and ends the example Flow |

The SDK transport enforces the connection's address policy and does not
follow redirects. A request with an absolute URL must use the configured
API origin. Check the provider's records after an `uncertain` result.

From this directory, start the desired Worker with the hosted project
environment configured.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' run --locked --example send_request
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' run --locked --example post_non_idempotent
```

For local verification, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex
development service. The Worker tests use a loopback OAuth and API fixture
to verify token rotation, 503 retry, token redaction, and one POST when
the API returns 500. The conformance test replays the Go recordings for
both operations.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/send_request.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/oauth2-http-rust-send
dexcli visualize examples/post_non_idempotent.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/oauth2-http-rust-post
```

The static visualizer warns about external SDK Step types and completion
targets. The Worker tests run both transitions. Hosted provider consent
and Dex Web authorization remain unverified.
