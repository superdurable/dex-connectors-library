# Amazon SQS Python queue consumer

This Flow receives one batch from the static `amazon-sqs / amazon-sqs-orders`
connection, then deletes each received message. An empty long poll completes
without a deletion. Other SQS rejection branches remain unwired and fail the
Flow, leaving messages for the queue's visibility timeout and redrive policy.

From `connectors/amazon/sqs/python`, install the package and generate strict
Flow Definition Graph 2.0 JSON:

```sh
uv sync --locked
mkdir -p build
dexcli visualize ./examples/queue_consumer/flow.py --language python \
  --python .venv/bin/python --schema-version 2.0 --json \
  --out ./build/amazon-sqs-queue-consumer
```

Start `dexcli dev -flow-rendering-dir ./build`. In Dex Web **Connections**,
configure `amazon-sqs / amazon-sqs-orders` using the
[authorization guide](../../../README.md). Set `defaultQueueUrl` to the full
queue URL, or provide `queueUrl` in the Flow input. The operation Steps have
no Configuration UI fields. Run the Worker with the project's
`DEX_CONNECTOR_CONFIG_FILE` and `DEX_FLOW_SERVICE_ADDRESS` environment:

```sh
uv run python -m examples.queue_consumer.worker
```

Start `SQSQueueConsumer` in Dex Web with a unique Flow ID and input `{}`.
The Flow returns the received batch. Messages must have a valid body MD5 and
receive count before they are deleted.

The real Dex integration test uses a local SQS stand-in with an OS-assigned
port and inert keys; it does not contact AWS:

```sh
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:<dex-port> \
  uv run pytest examples/queue_consumer/integration_test.py
```


## Sending messages and managing queues

The same Worker registers the seven Flows in [`operations.py`](operations.py). Start a Flow by type with a unique Flow ID. Inputs with an omitted queue URL use the connection's `defaultQueueUrl`. Provide your own test queue URL before sending, modifying settings, or deleting. For a FIFO send, include `messageGroupId` in the input.

| Flow type | Example input |
| --- | --- |
| `AmazonSQSSendMessagePython` | `{"body":"paid"}` |
| `AmazonSQSListQueuesPython` | `{"queueNamePrefix":"ord","maxResults":20}` |
| `AmazonSQSCreateQueuePython` | `{"queueName":"dex-sqs-test","attributes":{"VisibilityTimeout":"30"}}` |
| `AmazonSQSGetQueueURLPython` | `{"queueName":"dex-sqs-test"}` |
| `AmazonSQSGetQueueAttributesPython` | `{}` |
| `AmazonSQSSetQueueAttributePython` | `{"attributeName":"VisibilityTimeout","attributeValue":"45"}` |
| `AmazonSQSDeleteQueuePython` | `{"queueUrl":"https://sqs.eu-west-1.amazonaws.com/123456789012/dex-sqs-test"}` |

Set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest -q examples/queue_consumer/integration_test.py` to exercise the seven Flows with recorded provider replies. The test checks that a FIFO send keeps its deduplication ID through a 503 retry.
