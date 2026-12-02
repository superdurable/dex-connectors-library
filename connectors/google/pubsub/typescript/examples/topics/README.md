# Pub/Sub Flows (TypeScript)

The Worker registers the topic discovery Flow in `flow.ts` and one Flow for each remaining operation in `operations.ts`. Configure the static `google-pubsub` Dex Web connection using the [connector guide](../../../README.md). From the TypeScript package directory, run `npm run example:worker` and start the desired Flow with its operation input. The `npm run example:start` command starts topic discovery.

For local FDG 2.0 generation, link the built package under `node_modules/@superdurable/connector-google-pubsub`. Then run `dexcli visualize examples/topics/operations.ts --flow GooglePubSubPublishMessageTypeScript --schema-version 2.0 --lint app --json --out /tmp/google-pubsub-typescript-fdg --open=false` from the package directory.

With `dexcli dev -open=false` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `npm run test:integration` to exercise all operations through a Dex Worker and Client against local provider fixtures. Live Google OAuth and API calls have not been verified.
