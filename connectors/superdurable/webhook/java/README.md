# Webhook delivery for Java

Configure the `webhook-form` connection in Dex Web with the receiver's HTTPS delivery URL and signing secret. See the [connection guide](../README.md). Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex service address and run `./gradlew webhookWorker`. The [JavaWebhookSendEvent Flow](examples/io/superdurable/dexconnectors/webhook/SendEventFlow.java) delivers the JSON value in its `payload` field.

Verify the Standard Webhooks signature over the exact request bytes. A retry uses the same `Webhook-Id` and signs the delivery timestamp again. Use the ID to deduplicate events before applying side effects. The delivered branch returns the event ID and HTTP status.

Run `./gradlew check` to replay the Go provider recordings. With Dex running, `./gradlew dexDevTest` runs the Worker against a simulated HTTPS transport that verifies the signatures across a 503 retry.


## Receive submissions

The [submission Worker](examples/io/superdurable/dexconnectors/webhook/RequestReceivedFlow.java) serves `/webhooks/form-submission` and starts `JavaWebhookSubmission` for each accepted event ID. In Dex Web, select the `webhook-form` connection, configure its incoming authentication, and save the `form-submission-received` binding for `requestReceived`. A blank filter accepts all verified requests. To select event types, set `matchPointer` and `matchValues` together. For example, `/type` and `["submitted"]` select JSON submissions. For a form field, use `/type/0` to select its first value.

With your Dex project loaded, run `./gradlew webhookWorker --args=request-received`. The HTTP listener defaults to `127.0.0.1:8842`; set `WEBHOOK_BIND_ADDRESS` to change it. Each binding records accepted requests in its own durable inbox before acknowledgement. A filtered request receives HTTP 200 without starting a Flow. Senders should retry HTTP 503 using the same event ID.

Generate the example's FDG 2.0 with `dexcli visualize --language java --schema-version 2.0 --lint app --open=false --json --flow JavaWebhookSubmission --out /tmp/JavaWebhookSubmission examples/io/superdurable/dexconnectors/webhook/RequestReceivedFlow.java`.
