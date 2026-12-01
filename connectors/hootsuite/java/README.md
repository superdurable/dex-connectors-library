# Hootsuite Java connector

Use the Dex Web connection named `hootsuite`. The Java client resolves OAuth
credentials at query time and coordinates refresh through the Dex project
credential store. [Hootsuite connection setup](../README.md#connection-setup)

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Get outbound message](examples/io/superdurable/dexconnectors/hootsuite/GetMessageFlow.java) | `id` | ID, state, profile, and scheduled send time when available |
| [List scheduled posts](examples/io/superdurable/dexconnectors/hootsuite/ListScheduledPostsFlow.java) | `startTime`, `endTime`, optional `socialProfileId` and `cursor` | One page of scheduled posts and a continuation cursor |
| [List publishing profiles](examples/io/superdurable/dexconnectors/hootsuite/ListSocialProfilesFlow.java) | Empty object | Visible profile IDs, networks, and account labels |

Use UTC times ending in `Z` and a window of at most 28 days. Pass the returned
cursor to read the next page.

Run the Worker from this directory with the Dex hosted project environment
configured.

```sh
./gradlew --include-build ../../../sdkjava hootsuiteWorker
```

For local verification, point `DEX_FLOW_SERVICE_ADDRESS` at a Dex development
service. The Worker test refreshes an expired project credential, retries a
simulated provider response in each Flow, and compares the outputs with the
recorded Go results.

```sh
./gradlew --include-build ../../../sdkjava test dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/hootsuite/GetMessageFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/hootsuite-java-get-message
```

The static visualizer warns about SDK Step types and completion transitions,
and about the empty start input for the publishing profiles Flow. The Worker
test exercises those start and completion paths. Live OAuth consent and API
calls remain unverified.
