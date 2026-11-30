# DataEyes Java connector

Read a public HTTPS page as Markdown. The result contains its title and up to 100000 UTF-8 bytes of Markdown. Each read may consume reading quota. Use the search/reading Key for the fixed DataEyes Reader endpoint.

The [example Flow](examples/io/superdurable/dexconnectors/dataeyes/ReadWebPageFlow.java) uses the `dataeyes` connection, completes on `found` and leaves the other branches unwired. Follow the [connection guide](../README.md#configure-the-java-and-rust-examples-in-dex-web) to save the provider credentials. The Worker resolves them on each attempt. Supply the hosted project’s `DEX_PROJECT_*` settings to the Java Worker.

With Dex running and `DEX_FLOW_SERVICE_ADDRESS` set, start the Worker from this directory.

```sh
./gradlew dataEyesWorker
```

Start `JavaDataEyesReadWebPage` with `{"url":"https://example.com"}`. Generate its FDG 2.0 graph and run the provider and Worker tests from this checkout.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/dataeyes/ReadWebPageFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/dataeyes-java-flow
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

The tests check Go-recorded requests and outcomes. The Worker example completes against a local provider after a retry on a real Dex service. Live authorization and billing are unverified.
