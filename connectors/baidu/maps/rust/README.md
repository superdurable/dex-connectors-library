# Baidu Maps Rust connector

The [geocoding Flow](examples/geocode_address.rs) accepts a Chinese street address and an optional city.
The address limit is 128 UTF-8 bytes, and the city limit is 128 bytes. Leave the city blank for an unrestricted search.
The Flow returns the BD-09 longitude and latitude, the exact-match flag, the confidence and comprehension scores, and the match level.

## Run the example

Configure the `baidu-maps` connection in Dex Web Connections. The Worker loads the project from its environment and resolves `access_key` for each request. For a local connection, set `DEX_CONNECTOR_CONFIG_FILE` to the project file saved by Dex Web. Follow the [connection guide](../README.md) to create the provider key.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From this directory run
`cargo run --locked --example geocode_address` to start the [Worker](examples/geocode_address.rs).
Start `RustBaiduMapsGeocodeAddress` with the input `{"address":"北京市海淀区上地十街10号","city":"北京市"}`.

Generate its strict Flow Definition Graph with
`dexcli visualize examples/geocode_address.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/baidu-maps-rust`.

Dex CLI currently reports the SDK Query Step as external and its return Step as unreachable in the static graph.
The Worker integration test checks that actual branch transition.

## Verification

Run `cargo test --locked --all-targets` with Dex available at the configured address. The tests replay
Go-recorded provider requests and run the example through a 503 retry using a local HTTP fixture.
