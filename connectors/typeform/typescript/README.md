# Typeform connector for Dex TypeScript

`@superdurable/connector-typeform` provides `listForms`, `getForm`, `listResponses`, `upsertWebhook`, `listWebhooks`, `getWebhook`, and `deleteWebhook` operations for Dex Flows. The `responseSubmitted` Trigger verifies signed Typeform webhooks, filters by form ID, and records submissions in a durable inbox before delivery to Dex. Each operation uses a Typeform personal access token; `upsertWebhook` and `responseSubmitted` need `webhook_secret`. The other operations use the access token alone.

Declare a Typeform connection named `typeform-forms` in Dex Web. Create a personal token at <https://admin.typeform.com/user/tokens> with `forms:read`, `responses:read`, and `webhooks:write` scopes. For webhook registration, generate a separate signing secret and place it in the optional `webhook_secret` field. Keep both values in the connection, never in Flow input.

See [the runnable response recorder](examples/response-recorder/README.md) for signed delivery, durable restart, and a real Dex Flow. See [the runnable list forms example](examples/list-forms/README.md) for the Worker, starter, and Dex integration test. Its source contains the application API and static `ConnectionName`. `getForm` and `listResponses` return typed form and answer data. `upsertWebhook` uses a stable PUT by form ID and tag, so Dex may retry it safely; the echoed signing secret is discarded.

`dataCenter` selects the Typeform API host (`us`, `eu`, or `newEu`). `maxResponseBytes` bounds successful API bodies; a larger response selects `invalidResponse`. Provider 408, 429, 5xx, and transport failures retry through Dex. A provider rejection takes the named optional branch, which fails the Flow if the application leaves it unwired.

Run `npm run check` for package tests, types, and lint. Run `make test-connector-conformance CONNECTOR_DIRECTORY=connectors/typeform` from the repository root to replay Go recordings. The response recorder passed a real local Dex Worker, Client, persistence, and restart test with a signed stand-in delivery. Live Typeform authorization, webhook registration, and delivery have not been verified with an account.

The [webhook retirement Flow](examples/webhook-retirement/) uses `getWebhook`, `deleteWebhook`, and `listWebhooks` to remove the named registration and return the remaining tags.

Custom operation bindings must supply the three webhook management operations. The package client and generated mock already provide them.
