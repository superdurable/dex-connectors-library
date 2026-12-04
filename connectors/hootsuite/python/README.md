# Hootsuite for Dex Python

This package implements `listSocialProfiles`, `listScheduledPosts`, `schedulePost`, `getMessage`, and `deleteMessage` through the released Dex Python connector SDK. It uses the generated Hootsuite connection, typed operation models, Step factories, and OAuth refresh declaration.

See the [connector guide](../README.md) for Hootsuite Developer Portal setup. `schedulePost` can create a real scheduled message. An unknown outcome resends while possible sends stay below the send cap, and a definite refusal is never resent. If it returns `uncertain`, inspect Hootsuite Planner before requesting another post.

The Go-recorded provider scenarios in `conformance/connectors/hootsuite/scenarios.json` are replayed by this package's tests. Live Hootsuite authorization remains unverified.

The [message lookup Flow](examples/get_message/README.md) reads outbound message metadata. The [message deletion Flow](examples/delete_message/README.md) confirms deletion or a provider-confirmed missing message.
