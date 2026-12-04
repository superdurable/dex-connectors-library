# Tuya for Dex Rust

The [Worker](examples/get_device_details.rs) registers `RustTuyaGetDeviceDetails` on the static `tuya` connection. Configure the Tuya cloud project credentials and data center in Dex Web using the [connector guide](../README.md).

Start the Flow with `{"deviceId":"device123"}`, substituting the ID of a device linked to the project. The result includes the device ID, name, online state, category, product ID, and pairing and update times in Unix seconds. On each attempt the Step obtains a fresh access token and signs the device request with it. Device local keys, status readings, and authorization material are excluded from the result.

With Dex running and the project configured, set `DEX_FLOW_SERVICE_ADDRESS` to the server address and start the Worker from this directory.

```sh
cargo run --locked --example get_device_details
```

Run the Go-recorded request tests, the Worker retry test and the Flow definition check with these commands.

```sh
cargo test --locked --all-targets
dexcli visualize examples/get_device_details.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/tuya-rust-flow
```
