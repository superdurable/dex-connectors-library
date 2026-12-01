# WhatsApp Business for Rust

The [phone-number Worker](examples/list_phone_numbers.rs) runs `listPhoneNumbers` on the `whatsapp-business` connection. Configure your Meta system-user token in Dex Web Connections using the [connector authorization guide](../README.md). Supply the numeric WhatsApp Business Account ID as `businessAccountId`. To read the following page, pass the returned `nextCursor` as `after`.

Start the Worker with `cargo run --locked --example list_phone_numbers`. Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex service address. Run `cargo test --locked --example list_phone_numbers` to verify a 503 retry and page projection using a real local Dex Worker and a simulated Graph API. A live Meta account has not been used to verify this Rust operation.

The [text message Worker](examples/send_text_message.rs) sends plain text inside the customer service window. The [template message Worker](examples/send_template_message.rs) sends an approved template with its language code and ordered text substitutions. Run either with `cargo run --locked --example send_text_message` or `cargo run --locked --example send_template_message`. Both use the same connection and return the accepted WhatsApp message ID. A possibly delivered request can be repeated within the Step's send cap. A checkpointed message ID completes the Step without another send.
