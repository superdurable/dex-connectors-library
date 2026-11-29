# JiHu GitLab connector

[JiHu GitLab](https://gitlab.cn/) is operated by [极狐信息技术（湖北）有限公司](https://gitlab.cn/terms/statement). Its current [Projects API](https://docs.gitlab.cn/docs/jh/api/projects/) documents `GET /api/v4/projects` with `membership=true` and pagination. The [REST authentication guide](https://docs.gitlab.cn/docs/jh/api/rest/authentication/) documents the `PRIVATE-TOKEN` header. This connector lists one bounded page of projects joined by the token owner, returning only project ID, name, path with namespace, and next-page number. It does not return owners, email addresses, or repository contents.

## Connection

On [JihuLab.com](https://jihulab.com/) or your organization's HTTPS JiHu GitLab deployment, open **avatar > 编辑个人资料 > 访问 > 个人访问令牌**. Follow the [personal access token guide](https://docs.gitlab.cn/docs/jh/user/profile/personal_access_tokens/), create a token with `read_api` scope and an expiry, and enter the one-time token in the secret `api_key` field. Use an account with only the project memberships required by the Flow. Leave `baseUrl` blank for JihuLab.com. For a private deployment, set it to the HTTPS origin only, without `/api` or a path. HTTP is supported only for loopback development servers. A deployment origin cannot include an API path. The timeout and response-size fields have safe Dex Web defaults.

`listMemberProjects` accepts one-based `page` and `perPage`; zero values use page 1 and 20 projects. Page size is capped at 100. The optional `providerRejected`, `invalidResponse`, and `defect` branches remain unwired in the example. Transient HTTP and transport failures retry; authorization failures do not.

## Example

The [project catalog Flow](go/examples/project-catalog/) is a runnable Worker with static Dex connection name `jihugitlab`. Its local mock uses synthetic project metadata and is verified with a real Dex Worker and Client. Live JihuLab authorization, private deployment compatibility, and provider pagination remain unverified until connected to an approved account.

## Python

The first Python package lives in [`python/`](python/). It implements `listMemberProjects` with Go-equivalent branches and retries. Its runnable [member-project Flow](python/examples/member_projects/) uses a static `jihugitlab` connection and a real Dex Worker/Client test with a mock provider. Live authorization has not been verified.

## Java and Rust

Both Workers load the project connection named `jihugitlab`. The Java Flow is `JavaJiHuGitLabMemberProjectDirectory`. Run it from `java/` with `./gradlew memberProjectDirectoryWorker`. The Rust Flow is `RustJiHuGitLabMemberProjectDirectory`. Run it from `rust/` with `cargo run --example list_member_projects`. The [Java Worker](java/examples/io/superdurable/dexconnectors/jihugitlab/MemberProjectDirectoryWorker.java) and [Rust Worker](rust/examples/list_member_projects.rs) show the public Step factory and complete the Flow with the returned project page.

To check the Flow graphs from the connector directory, run these commands.

```sh
dexcli visualize java/examples/io/superdurable/dexconnectors/jihugitlab/MemberProjectDirectoryWorker.java --language java --schema-version 2.0 --lint app --open=false
dexcli visualize rust/examples/list_member_projects.rs --language rust --schema-version 2.0 --lint app --open=false
```

All five implementations preserve positive signed 64-bit project IDs. If the provider echoes the connection token in a project name or path, the Query selects `defect` and returns an empty result.
