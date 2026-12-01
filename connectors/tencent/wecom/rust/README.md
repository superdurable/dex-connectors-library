# WeCom for Rust

The [group robot Worker](examples/send_group_robot_message.rs) sends a text or Markdown message through the `wecom-robot` connection. Configure the group robot webhook key in Dex Web Connections using the [WeCom setup instructions](../README.md). The Worker resolves the key at execution time.

Run the Worker against a local Dex service with `cargo run --locked --example send_group_robot_message`. Set `DEX_FLOW_SERVICE_ADDRESS` to the service address. The example test uses a local HTTP fixture to verify retry and delivery through a real Dex Worker and Client. Run it with `cargo test --locked --example send_group_robot_message`. Live WeCom delivery remains unverified.

The [application Worker](examples/send_application_message.rs) runs `sendApplicationMessage` with the `wecom-app` connection. Configure the self-built application's corporate ID, agent ID and secret in Dex Web Connections. Start the Worker with `cargo run --locked --example send_application_message`.

The client caches tokens per corporate ID and secret. When WeCom rejects a cached token, the next attempt refreshes it. After a possibly delivered send, retries use identical request bodies and stop when the send cap is reached or 230 minutes have elapsed since the first Step attempt. The application example test verifies token rejection, refresh and delivery through a local Dex Worker and simulated WeCom API.
