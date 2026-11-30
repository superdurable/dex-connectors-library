# ZEGO TypeScript connector

Read ZIM room member counts through `getRoomUserCount` with a Dex Query Step. See [`examples/basic`](examples/basic) for a runnable Worker and Client. Configure the static `zego` connection in Dex Web Connections. Conformance replays all nine Go provider scenarios. Live provider authorization remains unverified.

Room counts use `SignedInteger`. Safe counts are numbers. Larger values retain their exact decimal digits in `rawJSON`. The runnable example uses `exactIntegerJSONCodec` for Step transitions, Attributes and Flow results.
