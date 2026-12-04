# Heap connector

The Go, Python, TypeScript, Java, and Rust `setUserProperties` Mutations send absolute string property values for one stable identity to Heap's server-side [Add User Properties API](https://developers.heap.io/reference/add-user-properties). All five languages also expose `trackEvent` and `setAccountProperties`. Repeating property updates overwrites those values with themselves; results only report acceptance. Property updates use `repeatOnUnknown: safe`: definite refusals select `providerRejected`, while unknown outcomes retry.

## Connect

Sign in to [Heap](https://heapanalytics.com), open **Account > Manage > Projects**, select the environment, and copy its numeric app ID into Dex Web `appId`. The ID is not secret; blank prevents calls. These ingestion endpoints do not use an authorization token. Leave `baseUrl` blank for the displayed US endpoint; for EU projects enter `https://c.eu.heap-api.com`. Do not append an API path. Leave `timeout` and `maxResponseBytes` blank for the displayed defaults; overrides use a positive Go duration and a positive byte count respectively. See [Heap's regional endpoint guidance](https://developers.heap.io/reference/server-side-apis-overview).

Pass a unique, permanent identity already used by Heap and one to fifty non-secret string properties, with names and values under 1024 bytes. A missing identity creates a user profile without events. Heap blocks `id` as a property name. Do not use a shared identity such as `guest`: merging people under one identity damages analytics. The server-side endpoint permits 30 requests per 30 seconds per identity and app ID. Select the right production or test app ID before starting a Flow.

`trackEvent` sends one custom event for an identified user. Its `idempotency_key` is derived from the stable Dex call ID, so unknown outcomes safely retry without duplicating the event. Event names are at most 1024 bytes; optional timestamps use RFC3339, and event properties must exclude `user_id`, `session_id`, and `screen_name`. `setAccountProperties` overwrites selected string values for an account ID configured in Heap; repeated requests are safe. Both operations use the existing app ID and regional endpoint. Heap's separate user deletion API requires a new auth token and is not available through this connector.

The runnable [Go](go/examples/user-properties/README.md), [Python](python/examples/user_properties/README.md), and [TypeScript](typescript/examples/user-properties/README.md) examples use the static `heap` connection. The Go Flow tracks a profile event before setting properties. Python and TypeScript replay the Go recordings for all three operations. Their Worker integration tests submit the same event from two distinct Flows and verify that a retry reuses its event key while the independent Flow receives a new key. Real Heap ingestion and Dex Web configuration have not been verified with a Heap account.

## Java and Rust

The Workers use the static `heap` connection. Start them with `DEX_FLOW_SERVICE_ADDRESS` pointing to a running Dex service.

| Operation | Java Flow | Rust Worker |
| --- | --- | --- |
| `setUserProperties` | [SetUserPropertiesFlow](java/examples/io/superdurable/dexconnectors/heap/SetUserPropertiesFlow.java) | [set_user_properties](rust/examples/set_user_properties.rs) |
| `setAccountProperties` | [SetAccountPropertiesFlow](java/examples/io/superdurable/dexconnectors/heap/SetAccountPropertiesFlow.java) | [set_account_properties](rust/examples/set_account_properties.rs) |
| `trackEvent` | [TrackEventFlow](java/examples/io/superdurable/dexconnectors/heap/TrackEventFlow.java) | [track_event](rust/examples/track_event.rs) |

From `java/`, set `HEAP_APP_ID` to the target environment's numeric ID and run `./gradlew heapWorker`. This example uses Heap's US endpoint. Applications with a loaded Dex project can call `HeapClient.fromProject(project, "heap")` to use the configured region and limits. From `rust/`, run `cargo run --example track_event`, `cargo run --example set_account_properties`, or `cargo run --example set_user_properties` with the named Dex project connection configured.

In Dex Web, start the chosen Flow with a unique Flow ID. For events supply `identity` and `event`. For property updates supply `identity` or `accountId` and a nonempty `properties` object containing string values.

From their package directories, `./gradlew test dexDevTest` and `cargo test --locked --all-targets` replay the Go recordings and exercise the three examples against a real Dex service and a local HTTP endpoint. To build the FDG 2.0 graphs, run these commands from the Heap connector directory.

```sh
for flow in SetUserPropertiesFlow SetAccountPropertiesFlow TrackEventFlow; do
  dexcli visualize "java/examples/io/superdurable/dexconnectors/heap/$flow.java" --language java --schema-version 2.0 --lint app --open=false --json --out "/tmp/heap-$flow"
done
for flow in set_user_properties set_account_properties track_event; do
  dexcli visualize "rust/examples/$flow.rs" --language rust --schema-version 2.0 --lint app --open=false --json --out "/tmp/heap-$flow"
done
```
