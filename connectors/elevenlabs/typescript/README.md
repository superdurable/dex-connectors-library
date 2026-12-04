# ElevenLabs TypeScript connector

Install with `npm install @superdurable/connector-elevenlabs@0.2.0`. The package provides all ten [ElevenLabs operations](../README.md). The manifest generates public models, operation definitions, typed Step factories, connection bindings, and scripted mocks. Configure the required API key using the [connection guide](../README.md#authorization-and-configuration).

Run `npm run check` to verify types, lint, conformance replay, tests, and package build. With a local Dex server running, set `DEX_FLOW_SERVICE_ADDRESS` and run `npm run test:integration` to exercise the Worker and Client with recorded provider responses.

The [operation Flows](examples/demo/operations.ts) exercise model discovery, history metadata and deletion, and voice reads, edits, settings, and deletion. History results contain operational metadata. Voice metadata edits send multipart fields, and updating settings replaces the five supplied values.

Custom connections passed to `newConnectionWithOperations` must provide all ten operations. Live ElevenLabs authorization and provider behavior remain unverified.
