# Webhook delivery for Rust

The [event delivery Worker](examples/send_event.rs) posts the JSON value in `payload` to the connection's HTTPS `deliveryUrl`. Configure the `webhook-form` connection and its signing secret in Dex Web using the [connector guide](../README.md). Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex service address and run `cargo run --locked --example send_event`.

The receiver can see repeated deliveries. Verify the Standard Webhooks signature over the exact request bytes and deduplicate on `Webhook-Id` when applying the event. A retry signs a new timestamp with the same ID. The Flow returns the ID and HTTP status. Request and response bodies are excluded from the receipt.

Run `cargo test --locked --test conformance` for the Go provider recordings. With Dex running, `cargo test --locked --example send_event` runs the Worker against a simulated receiver that verifies both signatures across a 503 retry.
