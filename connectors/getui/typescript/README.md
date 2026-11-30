# Getui TypeScript connector

Read-only `getDailyPushReport` for Dex TypeScript Flows. The [runnable example](examples/basic/) uses a real Dex Worker and Client. Configure `getui` in Dex Web Connections using the [provider guide](../README.md). Go-recorded provider scenarios are replayed in the package tests. Live provider authorization remains unverified.

Report counts are `SignedInteger` values. Counts in the JavaScript safe range are numbers. Outside that range the original signed integer is available as `rawJSON`. Use `exactIntegerJSONCodec` when consuming counts through a Step, Attribute or Flow result, as in the [example](examples/basic/flow.ts).
