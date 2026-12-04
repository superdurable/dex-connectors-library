# OAuth 2.0 HTTP for Java

The `sendRequest` Mutation makes a repeat-safe request to the API origin in
the named connection. A request can use a path under the configured API base
or an absolute URL on the same origin. The SDK HTTP client applies the
connection's address policy and returns redirect responses without following
them. The result carries status and a bounded, credential-redacted body.

Use `postNonIdempotent` for a POST that may take effect only once per Step
execution. A proven deferral such as HTTP 429 or 503 can retry. If the POST
may have reached the API and the outcome remains unknown, the Step selects
`uncertain`. Check the provider's records before taking further action.

The [Java Flow](examples/io/superdurable/dexconnectors/oauth2http/SendRequestFlow.java)
reads a path using the static `oauth2-http-api` connection. Use a path starting
with one slash, such as `/userinfo`. The
[non-idempotent POST Flow](examples/io/superdurable/dexconnectors/oauth2http/PostNonIdempotentFlow.java)
uses the same connection and accepts a path and a UTF-8 request body. All OAuth
settings and credentials come from the project connection described in the
[connector guide](../README.md).

Run the Worker from this directory with the hosted project environment
configured.

```sh
./gradlew --include-build ../../../../sdkjava oAuth2HttpWorker
```

Point `DEX_FLOW_SERVICE_ADDRESS` at a running Dex development service to run
the provider replay and Worker tests. The Worker uses a loopback fixture to
verify credential rotation, retries after a 503, token redaction, redirect
handling, and that a 500 after a POST ends the Flow as `uncertain` after one
request.

```sh
./gradlew --include-build ../../../../sdkjava test dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/oauth2http/SendRequestFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/oauth2-http-java-send-request
dexcli visualize examples/io/superdurable/dexconnectors/oauth2http/PostNonIdempotentFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/oauth2-http-java-post
```

The static visualizer reports warnings for the SDK Step and completion target.
The Worker test exercises both. Hosted provider consent and Dex Web
authorization remain unverified.
