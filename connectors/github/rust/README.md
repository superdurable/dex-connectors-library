# GitHub for Dex Rust

`dex-connector-github` provides typed GitHub Queries and Mutations with operation-specific Dex Step factories. Use **GitHub OAuth, public read-only** for the profile and public repository queries, including releases, changes, and issues. In Dex Web, follow the connection's Authorization guide to register the callback URL and authorize `read:user`, `user:email`, and `offline_access`. For private repository issues, select **GitHub OAuth, repository issues** for the issue example and authorize the `repo` and `offline_access` scopes. [GitHub connection setup](../README.md#authorization-methods)

| Operation | Runnable Flow | Connection name | Start input |
| --- | --- | --- | --- |
| `getAuthenticatedProfile` | [get_authenticated_profile](examples/get_authenticated_profile.rs) | `github-profile` | An empty JSON object |
| `listPublicRepositories` | [list_public_repositories](examples/list_public_repositories.rs) | `github-public-repositories` | `login` and optional `limit` |
| `listReleases` | [list_releases](examples/list_releases.rs) | `github-repository-releases` | `owner`, `repository`, and optional `page`, `pageSize`, and `maxBodyCharacters` |
| `listMergedPullRequests` | [list_merged_pull_requests](examples/list_merged_pull_requests.rs) | `github-repository-changes` | `owner`, `repository`, `mergedAfter` and `mergedBefore` as RFC 3339 timestamps, and optional `page` and `pageSize` |
| `listPullRequestFiles` | [list_pull_request_files](examples/list_pull_request_files.rs) | `github-repository-changes` | `owner`, `repository`, the pull request `number`, and optional `page` and `pageSize` |
| `listCommits` | [list_commits](examples/list_commits.rs) | `github-repository-changes` | `owner`, `repository`, `since` and `until` as RFC 3339 timestamps, and optional `path`, `ref`, `page`, and `pageSize` |
| `listIssues` | [list_issues](examples/list_issues.rs) | `github-repository-issues` | `owner`, `repository`, and optional `state`, `labels`, `creator`, `updatedSince`, `page`, `pageSize`, and `maxBodyCharacters` |
| `setIssueState` | [set_issue_state](examples/set_issue_state.rs) | `github-issue-filing` | `owner`, `repository`, `issueNumber`, `state` (`open` or `closed`), and optional `stateReason` |
| `replaceIssueLabels` | [replace_issue_labels](examples/replace_issue_labels.rs) | `github-issue-filing` | `owner`, `repository`, `issueNumber`, and the complete `labels` array. An empty array clears the set. |
| `createIssue` | [create_issue](examples/create_issue.rs) | `github-issue-filing` | `owner`, `repository`, `title`, and optional `body`, `labels`, and `assignees` |
| `createIssueComment` | [create_issue_comment](examples/create_issue_comment.rs) | `github-issue-filing` | `owner`, `repository`, `issueNumber`, and nonblank `body` |

The state and label examples require **GitHub OAuth, repository issues** and act on an existing issue number. A retry resends the same state or complete label set.

The two creation examples also use **GitHub OAuth, repository issues**. They record a stable Call ID marker in the issue or comment body and read back a possible earlier send before resending. The Step uses the manifest's default cap of three possible sends. Applications can override it through the operation-specific Step factory. At the cap, an unconfirmed write selects `uncertain`.

Start a Worker from this directory with `cargo run --example list_releases` or another example from the table. Use `DEX_CONNECTOR_CONFIG_FILE` for a local Dex Web connection or the hosted project's `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` when the server differs from `127.0.0.1:8801`. Generate the FDG 2.0 artifact for the example with `dexcli visualize examples/list_releases.rs --open=false --schema-version 2.0 --json --out -`.

Run `cargo test --locked --tests` from this directory to replay the Go provider scenarios and the OAuth refresh cases for both authorization methods. With a local `dexcli dev -open=false` server, run `cargo test --locked --examples -- --ignored` to run the examples on a real Dex Worker. The queries and absolute updates retry a simulated 503. The creation examples recover an earlier write after a simulated 502 and a failed initial lookup. The issue listing Flow tests each OAuth method. To use the SDK from this checkout, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'` before any `--` separator. Live GitHub authorization, refresh, and API calls remain unverified.
