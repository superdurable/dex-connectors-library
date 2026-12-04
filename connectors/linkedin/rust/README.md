# LinkedIn for Dex Rust

Configure the LinkedIn OpenID Connect application in Dex Web using the [LinkedIn authorization guide](../README.md). Supply the project configuration to the Worker and set `DEX_FLOW_SERVICE_ADDRESS` to your Dex server.

| Run from this directory | Dex Web connection | Flow |
| --- | --- | --- |
| `cargo run --example get_authenticated_profile` | `linkedin-profile` | Start `RustLinkedInGetAuthenticatedProfile` with `{}` to read the connected member’s profile and verified email. |
| `cargo run --example profile_changed` | `linkedin-profile-watcher` | Configure the `own-profile-changes` binding. A change starts `RustLinkedInProfileChange` with the previous profile, current profile and ordered list of changed fields. |

The [query Worker](examples/get_authenticated_profile.rs) resolves credentials for each Step attempt. A refresh-capable connection can renew a rejected token and repeat the request once. The [profile change Worker](examples/profile_changed.rs) saves its baseline and pending deliveries in project storage. Its first poll and changes to a picture URL signature alone produce no event. A different connected member establishes a new baseline. Polls run every 15 minutes by default, with a minimum interval of one minute.

With a running Dex server, run `cargo test --locked --all-targets`. Tests replay Go HTTP responses, profile parsing, cursor bytes and event IDs, then run both Workers using a fixture provider. They cover retries, credential rotation between Flows and delivery after restarting the Trigger. Live LinkedIn consent and provider behavior require a separately authorized connection.

To inspect the Flow graphs, run each command from this directory.

```sh
dexcli visualize examples/get_authenticated_profile.rs --language rust --schema-version 2.0 --lint app --open=false
dexcli visualize examples/profile_changed.rs --language rust --schema-version 2.0 --lint app --open=false
```
