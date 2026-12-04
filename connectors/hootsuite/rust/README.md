# Hootsuite Rust connector

Use the Dex Web connection named `hootsuite`. The connector resolves OAuth credentials on each operation and uses the SDK's coordinated refresh to store rotated tokens. [Hootsuite connection setup](../README.md#connection-setup)

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [List social profiles](examples/list_social_profiles.rs) | Empty object | Visible profile IDs, networks, and usernames |
| [Get outbound message](examples/get_message.rs) | `id` | Message state, destination profile, and scheduled send time when available |
| [List scheduled posts](examples/list_scheduled_posts.rs) | `startTime`, `endTime`, optional `socialProfileId`, optional `cursor` | One page of scheduled posts and a continuation cursor |
| [Schedule a post](examples/schedule_post.rs) | `socialProfileId`, `text`, `scheduledSendTime` | Scheduled message ID, state, and profile ID |
| [Delete an outbound message](examples/delete_message.rs) | `id` | Deletion acknowledgment |

Scheduling caps sends when a previous attempt may have reached Hootsuite. An unconfirmed write at the cap returns the `uncertain` branch. Deletion can retry safely.

Use UTC times with a `Z` suffix and an interval of at most 28 days. Pass the prior response's cursor to read the next page.

From this directory, start a Worker for the desired Flow with the Dex project environment configured.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --locked --example list_social_profiles
```

For local verification, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development service. The Worker tests run each Flow, retry a simulated transient response, and compare the output with the recorded Go result. Project credential tests verify OAuth refresh and rotation against a simulated endpoint.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
dexcli visualize examples/list_social_profiles.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/hootsuite-rust-profiles
```

The Rust visualizer reports unresolved SDK Step types and completion targets. The Worker tests exercise those transitions. Live OAuth consent and provider calls remain unverified.
