# Zhipu Java connector

The [example Flow](examples/io/superdurable/dexconnectors/zhipu/GenerateTextFlow.java) accepts a nonempty prompt of up to 64 KiB of UTF-8
and a maximum output token count of 1 through 4096. Zero selects 1024.
The connector sends one nonstreaming chat completion request per Step attempt.
A normal stop returns `generated`, a length stop returns `truncated`,
and a provider content filter returns `blocked`. The example wires `generated`.

## Run the example

The standalone Worker uses `ZHIPU_API_KEY` from its environment. Set `ZHIPU_MODEL` to select a different model. Applications using a loaded Dex project can use `ZhipuClient.fromProject(project, "zhipu")` to resolve the current credential for each request. Follow the [provider connection guide](../README.md) to create the key and select a model.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service, then start the
[Worker](examples/io/superdurable/dexconnectors/zhipu/ZhipuWorker.java) from this directory with `./gradlew zhipuWorker`.
Start `JavaZhipuGenerateText` with `{"maxOutputTokens":64,"prompt":"hello"}`.

Generate the Flow Definition Graph with
`dexcli visualize examples/io/superdurable/dexconnectors/zhipu/GenerateTextFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/zhipu-java`.
The analyzer marks the SDK Query Step as external and reports its return Step as unreachable.
The real Worker integration test exercises that transition.

## Verification

Run `./gradlew test dexDevTest` with a Dex service available. The tests replay the Go-recorded
HTTP requests and outputs and exercise a 503 retry through the example using a deterministic provider transport.
