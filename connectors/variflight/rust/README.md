# VariFlight for Rust

`Client::from_project` loads the named `variflight` connection. The client resolves both partner credentials for each request and signs the flight number and local departure date. The `found` branch returns the provider record count and the first twenty validated flight statuses. The optional `noData` branch represents provider error code 10. Configure credentials and IP allowlisting using the [connector guide](../README.md).

The [flight status Flow](examples/get_flight_status.rs) uses the static `variflight` connection. Start it with a JSON object containing `flightNumber` and `departureDate`. Run these commands from this package with Dex running and `DEX_FLOW_SERVICE_ADDRESS` set.

```sh
cargo run --locked --example get_flight_status
cargo test --locked --all-targets
dexcli visualize examples/get_flight_status.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/variflight-rust-fdg
```

The FDG analyzer reports an unresolved SDK Step type and an unreachable completion Step. The Worker integration test runs both Steps and verifies the returned flight statuses.
