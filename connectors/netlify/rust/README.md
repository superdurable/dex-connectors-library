# Netlify Rust connector

Bind a static Dex Web connection named `netlify` using a Netlify personal access token. The Worker resolves the token when each Step executes. The [connection guide](../README.md) covers provider setup.

| Runnable Flow | Input | Successful result |
| --- | --- | --- |
| [List sites](examples/list_sites.rs) | Empty object | First page of sites |
| [List deploys](examples/list_deploys.rs) | `siteId` | First page of deploys for the site |
| [Get site](examples/get_site.rs) | `siteId` | Site details |
| [Get deploy](examples/get_deploy.rs) | `siteId`, `deployId` | Deploy details |
| [Delete site](examples/delete_site.rs) | `siteId` | ID of the deleted site |
| [Cancel deploy](examples/cancel_deploy.rs) | `deployId` | Cancelled deploy details |

Site deletion and deploy cancellation use safe-to-repeat mutations. A definite 404 selects `notFound`. An ambiguous write response retries under the Step policy.

From this directory, start a Worker for the desired example with a configured Dex project environment. The repository uses the local connector SDK during development.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --locked --example get_site
```

To verify, start a headless Dex development service and set `DEX_FLOW_SERVICE_ADDRESS` to its address. Each example test runs a real Worker, retries a simulated Netlify 503, and checks the completed Flow output against a Go-recorded response.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/get_site.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/netlify-rust-get-site
```

The current Rust visualizer resolves the start form and the transition into the connector Step. It reports the imported SDK Step type as unresolved and its completion target as unreachable. The Worker tests exercise that transition for all six examples.
