# WeCom group robots for Dex Java

Configure the `wecom-robot` connection in Dex Web using the **Group robot webhook** sender method. The [connection guide](../README.md) explains where to find the private webhook key. Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex server, supply the project configuration to the Worker and run `./gradlew weComWorker` from this directory.

Start `JavaWeComSendGroupRobotMessage` with the fields accepted by the [group robot Flow](examples/io/superdurable/dexconnectors/wecom/SendGroupRobotMessageFlow.java). A text post accepts up to 2048 UTF-8 bytes and optional user ID and mobile mention lists. A markdown post accepts up to 4096 bytes and omits mentions. The Flow returns the accepted message type and content length.

WeCom group robots have no provider deduplication key. The connector checkpoints confirmed acceptance so a retried Step can finish without posting again. It limits resends after an unknown outcome. If WeCom responds with success but the response body breaks, the operation selects the uncertain branch immediately. The example wires the sent branch.

Run `./gradlew check` for provider replay and checkpoint tests. With Dex running, `./gradlew dexDevTest` starts the example Flow against a local HTTP fixture, verifies its retry after a 503, and checks the accepted result. Live delivery requires an authorized group robot connection.

Generate the Flow Definition Graph from this directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/wecom/SendGroupRobotMessageFlow.java --language java --schema-version 2.0 --lint app --open=false
```
