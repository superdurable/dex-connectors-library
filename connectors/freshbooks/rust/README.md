# FreshBooks connector for Rust

The [single-invoice Worker](examples/get_invoice.rs) and [invoice-list Worker](examples/list_invoices.rs) bind the project's `freshbooks` connection with `Client::from_project`. Both return typed records with signed integer IDs and decimal amounts stored as strings. Listing returns a page in provider order.

Follow the [connector guide](../README.md) to select the accounting account, enable the OAuth scopes and register the HTTPS redirect URI. The project credential provider loads rotating tokens during execution. Refresh requests include the same redirect URI.

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory run:

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With a configured Dex project, replace `test --all-targets --locked` with `run --example get_invoice` or `run --example list_invoices` to start the corresponding Worker.
