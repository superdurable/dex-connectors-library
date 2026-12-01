# WeCom for Rust

The [group robot Worker](examples/send_group_robot_message.rs) sends a text or Markdown message through the `wecom-robot` connection. Configure the group robot webhook key in Dex Web Connections using the [WeCom setup instructions](../README.md). The Worker resolves the key at execution time.

Run the Worker against a local Dex service with `cargo run --locked --example send_group_robot_message`. Set `DEX_FLOW_SERVICE_ADDRESS` to the service address. The example test uses a local HTTP fixture to verify retry and delivery through a real Dex Worker and Client. Run it with `cargo test --locked --example send_group_robot_message`. Live WeCom delivery remains unverified.
