# GitHub for Dex Rust

`dex-connector-github` provides typed GitHub Queries and operation-specific Dex Step factories. These examples use the **GitHub OAuth, public read-only** connection. In Dex Web, follow the connection's Authorization guide to register the callback URL and authorize `read:user`, `user:email`, and `offline_access`. [GitHub connection setup](../README.md#authorization-methods)

| Query | Runnable Flow | Connection name | Start input |
| --- | --- | --- | --- |
| `getAuthenticatedProfile` | [get_authenticated_profile](examples/get_authenticated_profile.rs) | `github-profile` | An empty JSON object |
| `listPublicRepositories` | [list_public_repositories](examples/list_public_repositories.rs) | `github-public-repositories` | `login` and optional `limit` |
| `listReleases` | [list_releases](examples/list_releases.rs) | `github-repository-releases` | `owner`, `repository`, and optional `page`, `pageSize`, and `maxBodyCharacters` |

Start a Worker from this directory with `cargo run --example list_releases` or another example from the table. Use `DEX_CONNECTOR_CONFIG_FILE` for a local Dex Web connection or the hosted project's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` when the server differs from `127.0.0.1:8801`. Generate the FDG 2.0 artifact for the example with `dexcli visualize examples/list_releases.rs --open=false --schema-version 2.0 --json --out -`.

Run `cargo test --locked --tests` from this directory to replay the Go provider scenarios and the OAuth refresh cases for both authorization methods. With a local `dexcli dev -open=false` server, run `cargo test --locked --examples -- --ignored` to send a simulated GitHub 503 through each real Dex Flow and verify the retry against a recorded successful response. To use the SDK from this checkout, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` before any `--` separator. Live GitHub authorization, refresh, and API calls remain unverified.
