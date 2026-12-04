# Webhook delivery for Rust

The [event delivery Worker](examples/send_event.rs) posts the JSON value in `payload` to the connection's HTTPS `deliveryUrl`. Configure the `webhook-form` connection and its signing secret in Dex Web using the [connector guide](../README.md). Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex service address and run `cargo run --locked --example send_event`.

The receiver can see repeated deliveries. Verify the Standard Webhooks signature over the exact request bytes and deduplicate on `Webhook-Id` when applying the event. A retry signs a new timestamp with the same ID. The Flow returns the ID and HTTP status. Request and response bodies are excluded from the receipt.

Run `cargo test --locked --test conformance` for the Go provider recordings. With Dex running, `cargo test --locked --example send_event` runs the Worker against a simulated receiver that verifies both signatures across a 503 retry.


## Receive submissions

The [submission Worker](examples/request_received.rs) serves `/webhooks/form-submission` and starts `RustWebhookSubmission` for each accepted event ID. In Dex Web, select the `webhook-form` connection, configure its incoming authentication, and save the `form-submission-received` binding for `requestReceived`. A blank filter accepts all verified requests. To select event types, set `matchPointer` and `matchValues` together. For example, `/type` and `["submitted"]` select JSON submissions. For a form field, use `/type/0` to select its first value.

With your Dex project loaded, run `cargo run --locked --example request_received`. The HTTP listener defaults to `127.0.0.1:8842`; set `WEBHOOK_BIND_ADDRESS` to change it. Each binding records accepted requests in its own durable inbox before acknowledgement. A filtered request receives HTTP 200 without starting a Flow. Senders should retry HTTP 503 using the same event ID.

Generate the example's FDG 2.0 with `dexcli visualize --language rust --schema-version 2.0 --lint app --open=false --json --flow RustWebhookSubmission --out /tmp/RustWebhookSubmission examples/request_received.rs`.
