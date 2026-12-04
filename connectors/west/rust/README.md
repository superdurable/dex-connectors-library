# West.cn domain catalog for Rust

The [domain catalog Worker](examples/list_domains.rs) reads one page of reseller domains from
the Dex Web connection named `west`. Follow the [connection instructions](../README.md#connection)
to configure the reseller username and API password. Each Execute attempt reads
the current credentials and signs the request using its timestamp.

Use `page` to select a one-based page (up to 1,000,000) and `limit` to request
1 to 100 domains. Zero selects page 1 or a limit of 20. The `listed` branch
returns the domain names and expiration dates in provider order, the page
number, the total pages and the total domain count. A transient server failure
or rate limit retries under the Step policy. HTTP 408, 429 and 5xx responses
honor the provider’s `Retry-After` header.

## Verify and run the Worker

Start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the server
address and run these commands from this directory. Configure the Worker’s
project environment before starting it with your saved connection.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_domains
```

Generate and lint the Flow Definition Graph with Dex CLI.

```sh
dexcli visualize examples/list_domains.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/west-rust-domain-catalog
```
