# Gusto connector for Rust

The [single-employee Worker](examples/get_employee.rs) and [employee-list Worker](examples/list_employees.rs) bind the project's `gusto` connection with `Client::from_project`. Both return typed employee records with the original UUID casing. Listing verifies the company UUID on every record and returns a page in provider order.

Follow the [connector guide](../README.md) to select the company, enable the employee read scope and register the HTTPS redirect URI. The project credential provider loads rotating tokens during execution. Refresh requests include the same redirect URI.

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory run:

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With a configured Dex project, replace `test --all-targets --locked` with `run --example get_employee` or `run --example list_employees` to start the corresponding Worker.

Generate and lint the FDG 2.0 definition for each example from this directory.

```sh
dexcli visualize examples/get_employee.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/gusto-get_employee --open=false
dexcli visualize examples/list_employees.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/gusto-list_employees --open=false
```
