# Youzan for Rust

`Client::from_project` binds the named Youzan connection and resolves its shop access token for each attempt. The `found` branch returns the authorized shop ID, name, role, business line, and any logo or homepage URL. See the [connector guide](../README.md) for Youzan Cloud permissions and token setup.

Start the [shop details Flow](examples/get_shop_basic.rs) with an empty JSON object (`{}`). The example uses the static `youzan` connection. Run these commands from this directory with Dex running and `DEX_FLOW_SERVICE_ADDRESS` set.

```sh
cargo run --locked --example get_shop_basic
cargo test --locked --all-targets
dexcli visualize examples/get_shop_basic.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/youzan-rust-fdg
```

The FDG analyzer reports an unresolved SDK Step type and an unreachable completion Step. The Worker integration test runs both Steps and verifies the returned shop details.
