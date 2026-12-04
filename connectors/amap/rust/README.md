# Amap Rust connector

The [geocoding Flow](examples/geocode_address.rs) accepts a Chinese street address and an optional city.
The address limit is 512 UTF-8 bytes, and the city limit is 128 bytes. Leave the city blank for an unrestricted search.
Amap returns candidates in provider order. The longitude is the first coordinate in each location pair. An empty list is a successful lookup.

## Run the example

Configure the `amap` connection in Dex Web Connections. The Worker loads the project from its environment and resolves `api_key` for each request. For a local connection, set `DEX_CONNECTOR_CONFIG_FILE` to the project file saved by Dex Web. Follow the [connection guide](../README.md) to create the provider key.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service. From this directory run
`cargo run --locked --example geocode_address` to start the [Worker](examples/geocode_address.rs).
Start `RustAmapGeocodeAddress` with the input `{"address":"北京市朝阳区阜通东大街6号","city":"北京"}`.

Generate its strict Flow Definition Graph with
`dexcli visualize examples/geocode_address.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/amap-rust`.

Dex CLI currently reports the SDK Query Step as external and its return Step as unreachable in the static graph.
The Worker integration test checks that actual branch transition.

## Verification

Run `cargo test --locked --all-targets` with Dex available at the configured address. The tests replay
Go-recorded provider requests and run the example through a 503 retry using a local HTTP fixture.
