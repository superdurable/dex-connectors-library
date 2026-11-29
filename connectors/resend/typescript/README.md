# Resend TypeScript connector

`@superdurable/connector-resend` provides the `sendEmail` Mutation and 31 resource Queries. The [operation list](../README.md#resource-queries-by-language) names each supported Query.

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

Run `npm run example:queries` to register the [31 resource query Flows](examples/resource-queries/flows.ts) on the Dex Web connection named `resend`. For example, `TypeScriptResendGetContact` takes `idOrEmail` and `TypeScriptResendListWebhookEvents` takes `webhookId` and optional pagination. The terminal Step returns the projected provider record or page.

`npm run integration:queries` verifies every query through a real Dex Worker and a retrying local HTTP provider. Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex service. To inspect a graph in an application with the package installed, run `dexcli visualize examples/resource-queries/get-contact.ts --language typescript --schema-version 2.0 --lint app --open=false`.
