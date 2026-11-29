# X Java connector

Each example registers a read-only Flow on the `x-twitter` connection. Look up a Post by decimal ID, read a profile by handle (without `@`), or search public Posts from the last seven days. A search accepts a nonblank expression up to 4096 UTF-8 bytes. The optional page size is 10–100 and zero uses the provider default. Pass the returned `nextToken` to fetch a subsequent page for the same query.

| Flow | Input | Output |
| --- | --- | --- |
| [JavaXGetUser](examples/io/superdurable/dexconnectors/xtwitter/GetUserFlow.java) | `username` | `UserMetadata` |
| [JavaXGetPost](examples/io/superdurable/dexconnectors/xtwitter/GetPostFlow.java) | `postId` | `PostMetadata` |
| [JavaXSearchRecentPosts](examples/io/superdurable/dexconnectors/xtwitter/SearchRecentPostsFlow.java) | `query`, optional `maxResults` and `nextToken` | `PostPage` |

The example Worker reads its app Bearer Token from `X_ACCESS_TOKEN`. It uses the public X API by default. Set `X_BASE_URL` only for a trusted gateway, including its version path. Applications with a loaded Dex project can call `XClient.fromProject` to resolve the connection credential on each read. See the [X authorization guide](../README.md).

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From this directory, start the Worker or run the provider replay and Worker integration tests with the checkout SDK.

```sh
./gradlew --include-build "$(cd ../../../../sdkjava && pwd -P)" xWorker
./gradlew --include-build "$(cd ../../../../sdkjava && pwd -P)" test dexDevTest
```

The Worker tests run against a local X API fixture that returns HTTP 503 on the first read and the recorded success response on retry. Generate the FDG 2.0 graph for any example by substituting its source path in this command.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/xtwitter/GetUserFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/x-user-java --open=false
```

The source visualizer warns about the SDK Query Step and its completion edge. The Worker tests exercise this transition.
