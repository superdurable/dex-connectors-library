# Youdao Java connector

The [translation Flow](examples/io/superdurable/dexconnectors/youdao/TranslateTextFlow.java) calls `translateText` on the `youdao` connection. Supply `text`, `sourceLanguage`, and `targetLanguage`. The source accepts `auto`. The operation accepts up to 5000 Unicode code points and returns the translations together with the requested languages. Each request uses a fresh 16-byte salt, a Unix timestamp, and a v3 SHA-256 signature.

Follow the [provider connection guide](../README.md) to obtain credentials. A retry can incur another translation charge. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The example Worker reads `YOUDAO_APP_KEY` and `YOUDAO_APP_SECRET` from its environment. `YOUDAO_BASE_URL` selects an optional trusted API endpoint. Applications with a loaded project can use `YoudaoClient.fromProject(project, "youdao")` to resolve credentials at call time.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" youdaoWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

Start `JavaYoudaoTranslateText` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and completed translation. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/youdao/TranslateTextFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/youdao-java --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
