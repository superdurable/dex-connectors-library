# SNS notification intake

The Worker receives signed SNS messages at `/sns/notifications`. Each notification starts a Flow identified by `sns-notification-<MessageId>`. Its output and registered Attribute contain the verified message, subject when supplied, topic ARN, message ID and UTC publication timestamp. The payload retains nanosecond precision. The Python SDK’s event time uses microsecond precision.

1. Start Dex with `dexcli dev -open=false`. Configure the static `amazon-sns` connection in Dex Web with the AWS Region and credentials described in the [connector guide](../../../README.md). Set `DEX_FLOW_SERVICE_ADDRESS` and the project configuration for the Worker.
2. Register the Worker and configure the `sns-notification` binding. Open [SNS Console](https://console.aws.amazon.com/sns), select the connection Region, open **Topics**, and select the topic. Copy its complete non-secret ARN into **Notification topic** in Dex Web. The binding requires a topic. Restart the Worker to load saved changes.
3. Forward a public HTTPS route to the Worker’s `/sns/notifications` endpoint. In SNS Console, open the topic, select **Create subscription**, choose **HTTPS** and enter the public URL. Leave raw message delivery disabled so SNS sends its signed envelope. The Worker verifies and confirms the subscription. A signed unsubscribe confirmation is acknowledged without creating a Flow.
4. Publish a message on the topic and look up the Flow by the SNS message ID. The project inbox persists each verified notification before acknowledgement. When several bindings share the endpoint, the Python SDK retries delivery until every configured source can record the notification.

From the Python package directory run

```sh
uv run --with uvicorn python -m examples.notification.main
```

The listener defaults to `127.0.0.1:8864`. Set `SNS_BIND_ADDRESS` to override it. The endpoint fetches signing certificates from the regional SNS HTTPS host and verifies their chain against the system’s trusted roots. It uses the same regional host for signed subscription confirmations.

Verify the Flow graph and the real Dex example locally with

```sh
dexcli visualize examples/notification/flow.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --open=false --out /tmp/sns-notification-fdg
uv run --frozen pytest examples/notification/integration_test.py
```
