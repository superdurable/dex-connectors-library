# Hootsuite deleteMessage Flow

Delete one outbound message by its Hootsuite ID. Configure the static `hootsuite` connection in Dex Web using the [connector guide](../../../README.md). Deletion removes the supplied message when its provider state permits. The registered Attribute stores the confirmed result.

From the TypeScript package directory, build the package and run `npx tsx examples/delete-message/worker.ts`. In another terminal, run `npx tsx examples/delete-message/start.ts "$MESSAGE_ID"` with the intended provider ID.

```sh
dexcli visualize examples/delete-message/flow.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/hootsuite-delete-message-fdg --open=false
npm run test:integration
```
