# RabbitMQ connector

The Go, Python, and TypeScript `getQueueMetrics` Queries read message and consumer counts for one queue through the [RabbitMQ Management HTTP API](https://www.rabbitmq.com/docs/http-api-reference#get-apiqueuesvhostname). They return only the virtual host, queue name, message count, consumer count, and state; no messages or credentials enter Flow state. The Go, Python, and TypeScript `publishMessage` Mutations use the [exchange publish endpoint](https://www.rabbitmq.com/docs/http-api-reference#put-apiexchangesvhostnamepublish) to send one UTF-8 message with an exchange and routing key.

Enable the `rabbitmq_management` plugin and obtain the TLS Management UI origin from your administrator. In Dex Web Connections enter that origin as `managementUrl`, without `/api`; enter a management user with permission to inspect the queue or write to the target exchange and its secret password from **Admin > Users**. Blank settings or credentials prevent calls. Leave `timeout` and `maxResponseBytes` blank for the displayed defaults. HTTPS is required except for loopback development. The default `guest` account is unsuitable for remote connections.

Pass the exact virtual host and queue name in Flow input. The default virtual host is `/`; it is percent encoded as `%2F` in the request path. A missing queue selects `notFound`; 429, 408, 5xx, and transport errors retry. A queue response without `messages`, `consumers`, or `state`, which RabbitMQ returns before it collects statistics for a freshly declared queue, also retries. Runnable [Go](go/examples/queue-inspection/README.md), [Python](python/examples/queue_inspection/README.md), and [TypeScript](typescript/examples/queue-inspection/README.md) examples use the static `rabbitmq` connection. Go-recorded conformance and real Dex integration tests use deterministic provider fixtures. The publishing examples in all three languages have been verified against a local RabbitMQ 4.4.1 broker.

For publishing, set `virtualHost` to the target virtual host, `exchange` to an exchange name (or empty for the default exchange), `routingKey` to a bound routing key or queue name for the default exchange, and `payload` to UTF-8 text up to 1 MiB. The response reports only whether RabbitMQ routed the message; the payload never enters the Result or Attribute. `publishMessage` uses a three-send limit because RabbitMQ does not deduplicate Management API publishes. A lost response can cause a duplicate, and an unconfirmed outcome after the limit selects `uncertain`. The Management HTTP API is intended primarily for management; RabbitMQ recommends an AMQP client for sustained messaging.

## Rust

The [Rust package](rust/README.md) includes runnable Workers for queue inspection and message publishing through the Management API. Both resolve basic credentials from the named Dex connection.

## Java

The [Java package](java/README.md) includes queue inspection and message publishing Flows. The Worker uses the named `rabbitmq` project connection and resolves its credentials for each attempt.
