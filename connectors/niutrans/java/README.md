# NiuTrans Java connector

The [translation Flow](examples/io/superdurable/dexconnectors/niutrans/TranslateTextFlow.java) calls `translateText` on the `niutrans` connection. Supply `text`, `from`, and `to`. Select different source and target language codes. The operation accepts up to 1000 Unicode code points and returns `translatedText`.

Follow the [provider connection guide](../README.md) to obtain credentials. A retry can incur another translation charge. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The example Worker reads `NIUTRANS_API_KEY` from its environment. `NIUTRANS_BASE_URL` selects an optional trusted API endpoint. Applications with a loaded project can use `NiuTransClient.fromProject(project, "niutrans")` to resolve credentials at call time.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" niuTransWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

Start `JavaNiuTransTranslateText` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and completed translation. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/niutrans/TranslateTextFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/niutrans-java --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
