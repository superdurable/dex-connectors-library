# Deel for Rust

`Client::from_project` binds a named Deel connection. It resolves the organization token on every read. Use the operation-specific Step factories to get a contract or list contracts, tasks, amendments, and termination reasons. Returned models contain contract metadata and workflow states. Follow the [connection guide](../README.md) to set up the organization token and select Sandbox or Production.

The [contract lookup](examples/get_contract.rs) and [contract listing](examples/list_contracts.rs) Workers each use the static `deel` connection. Start `RustDeelGetContract` with a `contractId`. Start `RustDeelListContracts` with an empty object, or specify `afterCursor` and `limit` to continue a page. The lookup wires `found` and the listing wires `listed`.

From this directory, with a local Dex service running and `DEX_FLOW_SERVICE_ADDRESS` set:

```sh
cargo run --locked --example get_contract
cargo run --locked --example list_contracts
cargo test --locked --all-targets
dexcli visualize examples/list_contracts.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/deel-rust-list
```

The FDG analyzer validates both examples and reports warnings for the external SDK Query Step and its completion edge. The Worker integration tests exercise both Steps with a retry.
