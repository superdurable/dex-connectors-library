# WeCom messaging for Dex Java

Configure the `wecom-robot` connection in Dex Web using the **Group robot webhook** sender method. The [connection guide](../README.md) explains where to find the private webhook key. Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex server, supply the project configuration to the Worker and run `./gradlew weComWorker` from this directory.

Start `JavaWeComSendGroupRobotMessage` with the fields accepted by the [group robot Flow](examples/io/superdurable/dexconnectors/wecom/SendGroupRobotMessageFlow.java). A text post accepts up to 2048 UTF-8 bytes and optional user ID and mobile mention lists. A markdown post accepts up to 4096 bytes and omits mentions. The Flow returns the accepted message type and content length.

WeCom group robots have no provider deduplication key. The connector checkpoints confirmed acceptance so a retried Step can finish without posting again. It limits resends after an unknown outcome. If WeCom responds with success but the response body breaks, the operation selects the uncertain branch immediately. The example wires the sent branch.

Run `./gradlew check` for provider replay and checkpoint tests. With Dex running, `./gradlew dexDevTest` starts the example Flow against a local HTTP fixture, verifies its retry after a 503, and checks the accepted result. Live delivery requires an authorized group robot connection.

## Self-built application messages

Configure the `wecom-app` connection with the **Self-built application** sender method and the corporate ID, agent ID and secret from the [connection guide](../README.md). Run `./gradlew weComWorker --args=application`. Start `JavaWeComSendApplicationMessage` with the fields in the [application Flow](examples/io/superdurable/dexconnectors/wecom/SendApplicationMessageFlow.java). Choose individual users, departments and tags, or set `toAllMembers` to reach every visible member. Text and markdown allow up to 2048 UTF-8 bytes. Only text supports confidential delivery.

The client shares one token exchange across concurrent sends for the same corporate ID and secret. It refreshes the cached token ahead of expiry and invalidates a token rejected by WeCom. Each send enables WeCom’s four-hour duplicate check. After an ambiguous send, a retry can resend only within its send cap and before 3 hours 50 minutes have elapsed since the first attempt. The result includes the message ID and skipped recipients. A Worker recovering an accepted checkpoint can restore the ID without resending. Skipped-recipient lists are empty on that recovery path.

The application Worker test makes the local provider revoke its first token and checks that a new token is fetched before the byte-identical resend. Live application and group delivery require authorized WeCom connections.

Generate both Flow Definition Graphs from this directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/wecom/SendGroupRobotMessageFlow.java --language java --schema-version 2.0 --lint app --open=false
dexcli visualize examples/io/superdurable/dexconnectors/wecom/SendApplicationMessageFlow.java --language java --schema-version 2.0 --lint app --open=false
```
