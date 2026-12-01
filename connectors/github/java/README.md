# GitHub for Dex Java

`io.superdurable:dex-connector-github:0.1.0` provides typed GitHub Queries and operation-specific Step factories in `GitHubSteps`. The examples share the static `github-public-reads` connection. Select **GitHub OAuth, public read-only** and follow the Authorization guide in Dex Web to set the redirect URI and grant `read:user`, `user:email`, and `offline_access`. [GitHub connection setup](../README.md#authorization-methods)

| Query | Runnable Flow | Start input |
| --- | --- | --- |
| `getAuthenticatedProfile` | [GetAuthenticatedProfileFlow](examples/io/superdurable/dexconnectors/github/GetAuthenticatedProfileFlow.java) | An empty JSON object |
| `listPublicRepositories` | [ListPublicRepositoriesFlow](examples/io/superdurable/dexconnectors/github/ListPublicRepositoriesFlow.java) | GitHub `login` and optional `limit` |
| `listReleases` | [ListReleasesFlow](examples/io/superdurable/dexconnectors/github/ListReleasesFlow.java) | `owner`, `repository`, and optional `page`, `pageSize`, and `maxBodyCharacters` |

Run `./gradlew githubWorker` from this directory. Supply the hosted project's `DEX_PROJECT_*` environment. SDK `0.1.0` requires hosted project configuration for the standalone Worker. Set `DEX_FLOW_SERVICE_ADDRESS` when the server differs from `127.0.0.1:8801`. Generate an example's FDG 2.0 with `dexcli visualize examples/io/superdurable/dexconnectors/github/ListReleasesFlow.java --open=false --schema-version 2.0 --json --out -`.

Run `./gradlew --include-build ../../../sdkjava test` for the Go provider recordings and the generated OAuth refresh cases. With a local `dexcli dev -open=false` server, run `./gradlew --include-build ../../../sdkjava dexDevTest` to verify all three Flows against a simulated GitHub 503 followed by recorded responses. Live GitHub authorization, refresh, and API calls remain unverified.
