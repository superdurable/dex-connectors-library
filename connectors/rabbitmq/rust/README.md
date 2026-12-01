# RabbitMQ for Dex Rust

Enable the RabbitMQ management plugin and configure the named connection `rabbitmq` in Dex Web. Use the [connector guide](../README.md) to set its Management API origin, username and password. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex server and supply the project configuration to the Worker.

| Run from this directory | Flow type | Start input |
| --- | --- | --- |
| `cargo run --example get_queue_metrics` | `RustRabbitMQGetQueueMetrics` | `{"virtualHost":"/","name":"work"}` |
| `cargo run --example publish_message` | `RustRabbitMQPublishMessage` | `{"virtualHost":"/","exchange":"","routingKey":"work","payload":"hello"}` |

The [metrics Worker](examples/get_queue_metrics.rs) returns queue identity, message and consumer counts, and state. It retries when the queue exists but RabbitMQ has yet to collect its counters. The [publish Worker](examples/publish_message.rs) completes when RabbitMQ confirms that it routed the message. An empty exchange selects the default exchange. RabbitMQ does not deduplicate a publish by Dex call ID. If a reply is lost, a bounded resend may duplicate a message. When the send budget is exhausted and delivery is still unknown, the operation selects the `uncertain` branch.

With Dex running, `cargo test --locked --all-targets` replays Go provider requests and decisions, then exercises both examples with a local HTTP fixture that returns a 503 before succeeding. These tests use fixture credentials. Running against a live broker requires a connection authorized for the selected virtual host, queue and exchange.

Generate each Flow Definition Graph from this directory.

```sh
dexcli visualize examples/get_queue_metrics.rs --language rust --schema-version 2.0 --lint app --open=false
dexcli visualize examples/publish_message.rs --language rust --schema-version 2.0 --lint app --open=false
```
