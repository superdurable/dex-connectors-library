# RabbitMQ for Dex Java

Enable the RabbitMQ management plugin and follow the [connection guide](../README.md) to configure the Management API origin, username and password in the Dex Web connection named `rabbitmq`. Supply the project configuration to the Worker, set `DEX_FLOW_SERVICE_ADDRESS` to your Dex server and run `./gradlew rabbitMQWorker` from this directory.

| Flow | Start input | Result |
| --- | --- | --- |
| [JavaRabbitMQGetQueueMetrics](examples/io/superdurable/dexconnectors/rabbitmq/GetQueueMetricsFlow.java) | `{"virtualHost":"/","name":"work"}` | Returns the queue name, virtual host, message and consumer counts, and queue state. Missing statistics cause a retry. |
| [JavaRabbitMQPublishMessage](examples/io/superdurable/dexconnectors/rabbitmq/PublishMessageFlow.java) | `{"virtualHost":"/","exchange":"","routingKey":"work","payload":"hello"}` | Publishes through the default exchange and completes when RabbitMQ confirms routing. |

The Management API does not deduplicate publishes. If the reply is lost, the Step may resend within its configured send budget. An earlier unconfirmed send can leave the result uncertain even when a later exchange reports no route. The example wires the confirmed `published` branch.

Run `./gradlew check` to replay Go provider scenarios. With Dex running, `./gradlew dexDevTest` runs both examples against a fixture broker that returns HTTP 503 on the first attempt. To exercise the live broker, use a connection with appropriate permissions in the selected virtual host.

Generate the example Flow Definition Graphs from this directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/rabbitmq/GetQueueMetricsFlow.java --language java --schema-version 2.0 --lint app --open=false
dexcli visualize examples/io/superdurable/dexconnectors/rabbitmq/PublishMessageFlow.java --language java --schema-version 2.0 --lint app --open=false
```
