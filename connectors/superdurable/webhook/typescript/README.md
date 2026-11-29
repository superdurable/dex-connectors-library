# Webhook TypeScript connector

`@superdurable/connector-superdurable-webhook` implements the `sendEvent` Mutation. The `requestReceived` Trigger verifies inbound JSON or form requests with HMAC-SHA256, Standard Webhooks, or a shared token, then saves accepted events in a durable project inbox before HTTP 200. The TypeScript operation sends a JSON payload to the connection's HTTPS `deliveryUrl` with Standard Webhooks `webhook-id`, `webhook-timestamp`, and `webhook-signature` headers. The `webhook-id` is stable for a Dex Call; receivers must deduplicate it for at least the effective retry window.

Use the runnable [request-intake example](examples/request-intake/README.md) for verified inbound delivery and a Dex Flow. Use the runnable [send-event example](examples/send-event/README.md) to register a Worker and start a Flow. Set `webhook-events` in Dex Web with a delivery URL and signing secret. The secret stays in the credential broker and does not enter Flow input or output. A 2xx answer selects `delivered`; 408, 409, 425, 429, 5xx, and transport failures retry; other non-2xx answers select `rejected`. Invalid settings, credentials, or payloads select `defect`.

Run `npm run check` for package tests and `npm run test:integration` with `DEX_FLOW_SERVICE_ADDRESS` pointing at `dexcli dev` for the real Dex integration test. Live receiver behavior has not been verified.

A numeric event ID or filter value uses its original JSON spelling. The durable inbox also preserves numeric precision in `jsonBody`. Values that JavaScript would round or reformat use native raw JSON tokens. Serializing the payload with `JSON.stringify` reproduces those tokens.
