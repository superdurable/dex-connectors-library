# WPS 365 for Rust

The Rust package provides the `listFolderFiles` Query and its typed Step factory. The [folder listing Worker](examples/list_folder_files.rs) uses the static `kingsoftoffice` connection. Configure APPID, APPKEY and optional KSO-1 signing using the [connection guide](../README.md).

Start `RustWpsListFolderFiles` with `driveId` and `parentId`. Use `0` to list the drive root. Set `pageToken` to the previous page's `nextPageToken` to continue. Each page returns file identifiers, names, types and sizes in bytes. Credentials are resolved per Step attempt. The client caches application tokens until five minutes before expiry and fetches a new token when the application credentials change.

From this directory, with a configured project and local Dex server:

```sh
cargo run --locked --example list_folder_files
cargo test --locked --all-targets
dexcli visualize examples/list_folder_files.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/wps-rust-folder
```

Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside `127.0.0.1:8801`. The Worker integration test verifies retry, token reuse, rotation and signing against a recorded provider.
