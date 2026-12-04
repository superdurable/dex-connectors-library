# XiaoeTech for Rust

The [root goods categories Worker](examples/list_root_goods_categories.rs) runs `RustXiaoeTechListRootGoodsCategories` on the static `xiaoetech` connection. Configure the application ID, client ID and secret key using the [authorization guide](../README.md). Start the Flow with an empty object. Its result contains each root category’s ID, title and child-category flag.

With Dex running and the project connection configured, start the Worker from this directory.

```sh
cargo run --locked --example list_root_goods_categories
```

Use the following commands to replay the Go fixtures, test the Flow across a real Worker and inspect its definition. Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside the default address of `127.0.0.1:8801`.

```sh
cargo test --locked --all-targets
dexcli visualize examples/list_root_goods_categories.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/xiaoetech-rust-flow
```
