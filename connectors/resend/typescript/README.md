# Resend TypeScript connector

`@superdurable/connector-resend` provides the `sendEmail` and `sendBatchEmails` Mutations, 69 other Mutations and 58 resource Queries. The [operation list](../README.md#resource-queries-by-language) lists the supported resources and documents the branches for deletion, verification, cancellation, publication and stopping an automation.

Create a named `resend` connection and add the operation-specific
`newSendEmailStep` or `newGetEmailStep` to a Dex Flow. See the runnable
[welcome email example](examples/welcome-email/README.md) for the complete
Step factory and Worker setup. Keep the API key in Dex Web Connections; the
Flow input contains only email content.

Project connection configuration uses the manifest `timeout` field as a Go
duration such as `30s` (or an integer count of nanoseconds). Direct
`ResendClient` configuration uses `timeoutMs` in milliseconds. `sendEmail`
forwards only `from`, `to`, `subject`, and `html` to Resend.

`npm run check` runs TypeScript, lint, provider replay, and unit tests.
`npm run integration:welcome` verifies the example against a local Dex stack.

## Resource queries

Run `npm run example:queries` to register the [128 resource Flows](examples/resource-queries/flows.ts) on the Dex Web connection named `resend`. For example, `TypeScriptResendGetContact` takes `idOrEmail` and `TypeScriptResendListWebhookEvents` takes `webhookId` and optional pagination. The terminal Step returns the projected provider record or page.

`npm run integration:queries` verifies every query through a real Dex Worker and a retrying local HTTP provider. Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex service. To inspect a graph in an application with the package installed, run `dexcli visualize examples/resource-queries/get-contact.ts --language typescript --schema-version 2.0 --lint app --open=false`.

### Signed integer results

Counts, sizes and HTTP status codes use `SignedInteger`. Safe values are JavaScript numbers. Larger signed integers retain the exact JSON token and can be read with `BigInt(value.rawJSON)` after narrowing with `typeof value !== 'number'`. Use `exactIntegerJSONCodec` for receiving Steps, result Attributes and `singleOutput` when a result can contain these values. The [request log example](examples/resource-queries/get-log.ts) configures a receiving Step, and the [integration test](test/integration/resource-queries.integration.test.ts) reads back the largest signed 64-bit value from Dex.

The [batch delivery Flow](examples/resource-queries/send-batch-emails.ts) submits up to 100 messages and returns the IDs in input order. Each batch message accepts 1–50 recipients. Both delivery operations reuse the provider idempotency key on retry.

The [create-contact Flow](examples/resource-queries/create-contact.ts) uses `createContactInputWithDefaults` to build the operation input from an email address. Omitted names become empty strings and `unsubscribed` defaults to false.
