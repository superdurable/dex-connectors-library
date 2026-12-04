# Ping++ Rust connector

Read the payment status of a single charge. The [example Flow](examples/get_charge_status.rs) uses the static `pingpp` connection and completes on `fetched`.

Configure the `pingpp` connection in Dex Web and pass the project environment to the Worker. See the [connection guide](../README.md) for the required credentials.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `cargo run --example get_charge_status`. Start `RustPingPPGetChargeStatus` with input `{"chargeId":"ch_sample123"}`.

Run `cargo test --locked --all-targets` to replay provider responses and verify the example across a Dex retry.
