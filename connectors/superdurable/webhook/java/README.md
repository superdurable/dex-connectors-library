# Webhook delivery for Java

Configure the `webhook-form` connection in Dex Web with the receiver's HTTPS delivery URL and signing secret. See the [connection guide](../README.md). Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex service address and run `./gradlew webhookWorker`. The [JavaWebhookSendEvent Flow](examples/io/superdurable/dexconnectors/webhook/SendEventFlow.java) delivers the JSON value in its `payload` field.

Verify the Standard Webhooks signature over the exact request bytes. A retry uses the same `Webhook-Id` and signs the delivery timestamp again. Use the ID to deduplicate events before applying side effects. The delivered branch returns the event ID and HTTP status.

Run `./gradlew check` to replay the Go provider recordings. With Dex running, `./gradlew dexDevTest` runs the Worker against a simulated HTTPS transport that verifies the signatures across a 503 retry.
