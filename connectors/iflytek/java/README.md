# iFLYTEK Spark chat for Java

Start the Worker with the named project connection `iflytek`. Pass one nonblank `prompt` of up to 2,000 Unicode characters. The Flow returns assistant text, the selected model and the provider's input, output and total token counts. [Flow](examples/io/superdurable/dexconnectors/iflytek/CreateChatCompletionFlow.java) · [Worker](examples/io/superdurable/dexconnectors/iflytek/SparkWorker.java)

Configure the Spark HTTP API password for the chosen model in Dex Web. A repeated generation may incur another charge, so the default policy allows three attempts in five minutes. [Connection setup](../README.md)

Run these commands from this package. The integration test requires a running Dex server and serves provider replies locally.

```sh
./gradlew --include-build ../../../sdkjava build
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 ./gradlew --include-build ../../../sdkjava dexDevTest
./gradlew --include-build ../../../sdkjava sparkWorker
dexcli visualize examples/io/superdurable/dexconnectors/iflytek/CreateChatCompletionFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/spark-java --open=false
```

The Java graph analyzer reports the external Query Step as unresolved and the result Step as unreachable. The Worker test executes the transition after two retries.
