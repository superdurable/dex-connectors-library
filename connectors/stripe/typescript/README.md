# Stripe TypeScript connector

`@superdurable/connector-stripe` provides the same five API operations as the Go Stripe connector: hosted card and ACH Checkout Session creation, Checkout Session lookup, PaymentIntent lookup, and refund creation. The package uses `@superdurable/connectors-sdk` for Dex operation and connection contracts, including operation-specific Step factories. Its `mock` export supplies typed manifest scenarios for application tests.

The checked-in `src/generated/` contracts come from `connector.yaml` and the
Go operation structs. Run `go run ./cmd/connectorctl generate --lang typescript connectors/stripe/connector.yaml` from the repository root after either source changes.
`src/models.ts` keeps the narrower refund reason enum and input
validators; `src/connection.ts` keeps Stripe's credential decoding and public
constructor signatures. `src/steps.ts` keeps the published connection-name
validation error, requires the Stripe `Connection` class, and preserves the
public refund-reason union and explicit Step return types. `src/mock.ts`
re-exports generated cases and builds mock accessors with the published input
types.

## Install

```sh
npm install @superdurable/connector-stripe @superdurable/connectors-sdk @superdurable/dex
```

Use Node.js 22 or 24 and Dex TypeScript SDK 1.28.0 or later. The connector's `spec.languages.typescript.version` in `connector.yaml` is the published package version; it is independent of the Go connector version.

## Configure a connection

Create a restricted `rk_test_` or `rk_live_` key in [Stripe Dashboard > Developers > API keys](https://dashboard.stripe.com/apikeys). For PaymentIntent reads and refunds, grant PaymentIntent, Charge, and Refund read access plus Refund write access. Choose **API key only** in Dex Web Connections if the application uses only these API operations. Choose **API key and webhook** only when a separate webhook receiver is configured, and store the matching `whsec_` signing secret in that connection. Keep test and live modes aligned.

Choose **API key only** for the five operations or **API key and webhook** to receive signed Checkout Session events.

Load the project's connection at Worker startup with `loadFromEnvironment` from `@superdurable/connectors-sdk/projectconfig`, then call `newProjectConnection(project, ConnectionName)` with a static name defined by the application. Ordinary settings are pinned at startup; the private key is resolved immediately before each provider request. Never put the key in Flow input, Attributes, results, Streams, logs, or mock reports. For isolated tests, pass a `StaticCredentialProvider` holding a `SecretString` to `StripeClient` and bind it with `newConnection`.

Dex Web release identity and FDG 2.0 recognition for TypeScript depend on Dex CLI/Web R4 support. Until that release is available, a TypeScript Flow can run through Dex, but Dex Web Connections may not discover its operation configuration automatically. Configure the connection through the private project configuration path and verify it at Worker startup; do not put credentials in application code or Flow state.

## Run the card Checkout example

The [runnable example](examples/create-card-checkout-session/) registers one `CardCheckoutFlow` with the static `ConnectionName`, calls the operation-specific `newCreateCardCheckoutSessionStep`, and wires only the happy-path `created` branch. Its Worker and Client load the connection from the same private project configuration. From the package directory, start `dexcli dev` and set `DEX_FLOW_SERVICE_ADDRESS` to its server address. Set `DEX_CONNECTOR_CONFIG_FILE` to the mode-0600 Dex Web local `connections.json` file with a `stripe-payments` connection, then run:

```sh
npm run example:card-checkout
```

In another terminal, start a Flow with the checked-in nonsecret input:

```sh
npm run example:card-checkout:start -- examples/create-card-checkout-session/input.example.json
```

The Worker entrypoint uses these lines from [`main.ts`](examples/create-card-checkout-session/main.ts):

```ts
const project = await loadFromEnvironment();
const connection = newProjectConnection(project, ConnectionName);
await runCardCheckoutWorker(new CardCheckoutFlow(connection), stop.signal);
```

Change the sample URLs and customer email for a real test account. The sample uses no key in source or Flow input. For local integration against a fake Stripe endpoint, run `npm run test:integration` with `DEX_FLOW_SERVICE_ADDRESS` set to a running `dexcli dev` server.

## Operation behavior

`createCardCheckoutSession` and `createACHCheckoutSession` send Stripe's form-encoded `mode=payment` request with `card` or `us_bank_account`, respectively. Both copy bounded nonsecret metadata to the Session and PaymentIntent, and use the stable connector Call ID as `Idempotency-Key`. `createRefund` sends the same key and a `metadata[dex_call_id]` marker. After an unknown outcome that Stripe does not hint as retryable, it reads at most three pages of 100 refunds by PaymentIntent to find that marker. A confirmed match returns `refunded`; anything else retries with the same key.

All three writes are `repeatOnUnknown: safe`. Only HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422, or a 402 with a Stripe error, selects `providerRejected`. Every unknown outcome (any 409, including `idempotency_error` and `Stripe-Should-Retry: false`, any 5xx, and any other status) retries with the same key. Two outcomes a resend would only replay end the Step: a 5xx marked `Idempotent-Replayed: true` selects `uncertain` (for refunds, after read-back finds nothing), and an oversized or malformed success, which Stripe accepted, also selects `uncertain`; writes no longer select `invalidResponse`, and an oversized error response to a write retries with the same key. Unavailable credentials select `defect` only on the first attempt. The generated one-hour retry budget remains inside Stripe's key retention window. Any override must keep the complete retry window at most 23 hours.

Queries return `found`, `notFound`, `providerRejected`, `invalidResponse`, or `defect`. Writes return their happy path (`created` or `refunded`), `providerRejected`, `uncertain`, `invalidResponse`, or `defect`. Every route except the happy path is optional; an unwired route fails the Flow when selected. Provider response bodies are bounded; an oversized successful read selects `invalidResponse` and an oversized successful write selects `uncertain`, while oversized error responses to reads use HTTP status and headers for classification. The provider transport pins checked DNS addresses, rejects unsafe destinations, and does not follow redirects.

No live Stripe credentials are included with this package. The integration test runs the example Flow through a real Dex Worker and Client against a local Stripe HTTP fixture, including keyed retry and an unwired rejection. It does not verify live Stripe authorization, key permissions, Checkout settlement, or refund reconciliation against a real Stripe account.

## Receive Checkout Session events

The [checkout recorder](examples/checkout-recorder/main.ts) runs a webhook receiver and a Dex Worker.
Each matching Stripe event starts one Flow with a stable ID derived from the event ID.
The receiver verifies the signature on the original HTTP body and records the event in each
matching binding’s project inbox before acknowledging it. Restarting with the same project
replays pending delivery. A duplicate notification refers to the same Flow.

1. Start `dexcli dev -open=false` and load the [recorder Flow](examples/checkout-recorder/flow/workflow.ts) into Dex Web Connections.
2. Configure its `stripe` connection using **API key and webhook**. In Stripe Workbench, create a
   snapshot event destination for your account pointing to your public HTTPS URL at
   `/webhooks/stripe`. Save the matching mode’s API key and the destination's signing secret
   in Dex Web. [Stripe webhook setup](https://docs.stripe.com/webhooks)
3. Configure the `checkout-events` binding. Its optional `eventTypes` list accepts
   `checkout.session.completed`, `checkout.session.async_payment_succeeded`,
   `checkout.session.async_payment_failed`, and `checkout.session.expired`. An empty list
   receives all four. Subscribe the Stripe destination to the events you intend to receive.
4. Set `DEX_CONNECTOR_CONFIG_FILE` to the project file and run `npm ci && npm run build && npx tsx examples/checkout-recorder/main.ts`
   from this package. The local listener defaults to `127.0.0.1:8852`.
   Use `WEBHOOK_BIND_ADDRESS` to change it and `/readyz` to check binding readiness.

The local integration test runs against a real Dex server using signed fixture deliveries.
Run `npm run test:integration` with `DEX_FLOW_SERVICE_ADDRESS` set to that server.

Generate the recorder's Flow Definition Graph from the package directory after installing dependencies.

```sh
dexcli visualize examples/checkout-recorder/flow/workflow.ts --language typescript --schema-version 2.0 \
  --lint app --open=false --json --out /tmp/stripe-typescript-recorder --typescript-compiler ./node_modules/typescript
```
