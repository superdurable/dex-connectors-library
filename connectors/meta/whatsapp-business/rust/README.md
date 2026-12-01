# WhatsApp Business for Rust

The [phone-number Worker](examples/list_phone_numbers.rs) runs `listPhoneNumbers` on the `whatsapp-business` connection. Configure your Meta system-user token in Dex Web Connections using the [connector authorization guide](../README.md). Supply the numeric WhatsApp Business Account ID as `businessAccountId`. To read the following page, pass the returned `nextCursor` as `after`.

Start the Worker with `cargo run --locked --example list_phone_numbers`. Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex service address. Run `cargo test --locked --example list_phone_numbers` to verify a 503 retry and page projection using a real local Dex Worker and a simulated Graph API. A live Meta account has not been used to verify this Rust operation.
