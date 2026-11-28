# Instagram Business Java connector

Each example registers a read-only Flow on the `instagram-business` connection. The caller supplies a numeric ID and can request a subsequent media page with the cursor returned by the preceding call.

| Flow | Input | Output |
| --- | --- | --- |
| [JavaInstagramBusinessGetAccount](examples/io/superdurable/dexconnectors/instagrambusiness/GetAccountFlow.java) | `igUserId` | `InstagramAccount` |
| [JavaInstagramBusinessGetMedia](examples/io/superdurable/dexconnectors/instagrambusiness/GetMediaFlow.java) | `mediaId` | `InstagramMedia` |
| [JavaInstagramBusinessListMedia](examples/io/superdurable/dexconnectors/instagrambusiness/ListMediaFlow.java) | `igUserId`, optional `after` | `MediaListPage` |

The example Worker reads its token from `INSTAGRAM_USER_ACCESS_TOKEN`. Applications with a loaded Dex project can call `InstagramBusinessClient.fromProject` to resolve the connection credential on each read. See the [Meta authorization guide](../README.md).

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From this directory, start the Worker or run the provider replay and Worker integration tests with the checkout SDK.

```sh
./gradlew --include-build "$(cd ../../../../sdkjava && pwd -P)" instagramBusinessWorker
./gradlew --include-build "$(cd ../../../../sdkjava && pwd -P)" test dexDevTest
```

The Worker tests run against a local Graph API fixture that returns HTTP 503 on the first read and the recorded success response on retry. Generate the FDG 2.0 graph for any example by substituting its source path in this command.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/instagrambusiness/GetAccountFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/instagram-account-java --open=false
```

The source visualizer warns about the SDK Query Step and its completion edge. The Worker tests exercise this transition.
