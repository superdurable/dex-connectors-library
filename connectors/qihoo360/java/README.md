# Qihoo360 Java connector

The [example Flow](examples/io/superdurable/dexconnectors/qihoo360/GenerateTextFlow.java) accepts a nonempty prompt of up to 64 KiB of UTF-8
and a maximum output token count of 1 through 4096. Zero selects 1024.
The connector sends one nonstreaming chat completion request per Step attempt.
A normal stop returns `generated`, a length stop returns `truncated`,
and a provider content filter returns `blocked`. The example wires `generated`.

## Run the example

The standalone Worker uses `QIHOO360_API_KEY` from its environment. Set `QIHOO360_MODEL` to select a different model. Applications using a loaded Dex project can use `Qihoo360Client.fromProject(project, "qihoo360")` to resolve the current credential for each request. Follow the [provider connection guide](../README.md) to create the key and select a model.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service, then start the
[Worker](examples/io/superdurable/dexconnectors/qihoo360/Qihoo360Worker.java) from this directory with `./gradlew qihoo360Worker`.
Start `JavaQihoo360GenerateText` with `{"maxOutputTokens":256,"prompt":"Explain a deployment checkpoint."}`.

Generate the Flow Definition Graph with
`dexcli visualize examples/io/superdurable/dexconnectors/qihoo360/GenerateTextFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/qihoo360-java`.
The analyzer marks the SDK Query Step as external and reports its return Step as unreachable.
The real Worker integration test exercises that transition.

## Verification

Run `./gradlew test dexDevTest` with a Dex service available. The tests replay the Go-recorded
HTTP requests and outputs and exercise a 503 retry through the example using a deterministic provider transport.
