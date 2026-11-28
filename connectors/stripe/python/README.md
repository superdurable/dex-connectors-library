# Stripe connector for Python

`dex-connector-stripe` provides five async Stripe operations: hosted card and
ACH Checkout Session creation, Checkout Session and PaymentIntent reads, and
refund creation. Install the released package with:

```sh
pip install dex-connector-stripe==0.3.0
```

Use the `dex_connectors.stripe` import package. The connector requires Python
3.11 or newer, Dex Python SDK 1.28.0 or newer, and the released
`dex-connectors-sdk` version pinned in `pyproject.toml`.

## Configure a connection

The example uses the static connection name `stripe-payments`. In Stripe
Dashboard, choose Test or Live mode, then open **Developers > API keys** at
<https://dashboard.stripe.com/apikeys>. Create a restricted key with Checkout
Session create/read, PaymentIntent and Charge read, and Refund read/write
permissions for the operations you use. The secret begins with `rk_test_` or
`rk_live_`; a standard secret key begins with `sk_test_` or `sk_live_`.
Store it as `secret_key` using the **API key only** connection method. The
secret is resolved at call time and stays out of Flow input, Attributes,
results, receipts, and logs. The optional **API key and webhook** method also
requires a `whsec_` endpoint signing secret from **Developers > Webhooks >
select endpoint > Signing secret > Reveal**. The key and endpoint must use the
same Stripe mode. The checkout recorder uses this authorization method.

The default API endpoint is Stripe's public `/v1` endpoint. Set `endpoint`
only for an explicitly supported compatible gateway. `max_response_bytes`
defaults to one MiB; increase it only when valid complete provider responses
exceed that safety bound. Both values are connection configuration, never
secrets.

The package includes a generated `dex-connector.json` descriptor for Dex CLI
and Dex Web 1.28.0. The Python example uses the Go connector's strict FDG 2.0
graph for Dex Web Connections setup. Strict FDG analysis of its local-to-connector
route requires Dex CLI 1.28.1, which tracks the literal `dex.StepRef` analyzer fix
in issue #362 (dex#1086). Load the project with the Connector SDK's
`projectconfig.load_from_environment`, then call
`stripe.new_project_connection(project, "stripe-payments")`. It validates the
ordinary connection settings and resolves current private credentials for
each operation through `LoadedProject.resolve_credential`. Local Dex Web
credentials are re-read on every call. Do not put the Stripe key in a Flow
start input.

## Operation results

Checkout mutations return `created`, `providerRejected`, `uncertain`,
`invalidResponse`, or `defect`. Queries return `found`, `notFound`,
`providerRejected`, `invalidResponse`, or `defect`. Refund creation returns
`refunded`, `providerRejected`, `uncertain`, `invalidResponse`, or `defect`.
All writes send the stable Call ID as Stripe's `Idempotency-Key` and are
`repeatOnUnknown: safe`. Only HTTP 400, 401, 403, 404, 411, 413, 414, 415, or
422, or a 402 with a Stripe error, selects `providerRejected`; every unknown
outcome (any 409, any 5xx, or any other status) requests a Dex retry with the
same key. A 5xx that Stripe marks `Idempotent-Replayed: true` selects
`uncertain`, and so does an oversized or malformed success, because Stripe
accepted the write and a resend under the same key would only replay them;
writes no longer select `invalidResponse`. An oversized error response to a
write is an unknown outcome and retries with the same key. Refunds also write
the Call ID to `metadata[dex_call_id]` and search at most three refund pages
before retrying or, after a replayed 5xx, selecting `uncertain`. Keep any application retry override at most 23 hours because Stripe
retains idempotency keys for at least 24 hours.

`stripemock.Mock` exposes all five operations with the happy path scenario
from `connector.yaml` as the default. Its named scenario functions cover
every manifest mock branch. Pass `Mock("stripe-payments").connection()` to the
operation-specific Step factories to run a Flow with scripted answers. Provider
unit tests use `httpx.MockTransport` and do not require Stripe credentials.

## Runnable Flow

[`examples/create_card_checkout_session`](examples/create_card_checkout_session/README.md)
uses `new_create_card_checkout_session_step` with the static
`stripe-payments` connection, a `CardCheckoutInput` start value, and a real
Dex `AsyncWorker`. Its [`main.py`](examples/create_card_checkout_session/main.py)
binds the project and Worker with:

```python
project = await load_from_environment()
connection = new_project_connection(project, CONNECTION_NAME)
try:
    await run_worker(CardCheckoutFlow(connection))
finally:
    await connection.aclose()
    await project.close()
```

For Dex FDG 2.0 source analysis, pass an inline `annotations` mapping with
`groupId`, `groupLabel`, and `explanation` to each Step factory. Pass literal
Flow type and `connection_name` strings at their call sites. Factories also
accept `StepAnnotations` for programmatic registration.

The example integration test runs the Flow through a real Dex Worker and
Client with a credential-safe fake provider. A live Stripe account has not
been used to verify API-key authorization, card or ACH Checkout creation,
Checkout Session or PaymentIntent reads, refund creation, or refund
read-back reconciliation.

## Receive Checkout Session events

The [checkout recorder](examples/checkout_recorder/app.py) runs a webhook receiver and a Dex Worker.
Each matching Stripe event starts one Flow with a stable ID derived from the event ID.
The receiver verifies the signature on the original HTTP body and records the event in each
matching binding’s project inbox before acknowledging it. Restarting with the same project
replays pending delivery. A duplicate notification refers to the same Flow.

1. Start `dexcli dev -open=false` and load the [recorder Flow](examples/checkout_recorder/flow.py) into Dex Web Connections.
2. Configure its `stripe` connection using **API key and webhook**. In Stripe Workbench, create a
   snapshot event destination for your account pointing to your public HTTPS URL at
   `/webhooks/stripe`. Save the matching mode’s API key and the destination's signing secret
   in Dex Web. [Stripe webhook setup](https://docs.stripe.com/webhooks)
3. Configure the `checkout-events` binding. Its optional `eventTypes` list accepts
   `checkout.session.completed`, `checkout.session.async_payment_succeeded`,
   `checkout.session.async_payment_failed`, and `checkout.session.expired`. An empty list
   receives all four. Subscribe the Stripe destination to the events you intend to receive.
4. Set `DEX_CONNECTOR_CONFIG_FILE` to the project file and run `uv run --extra examples python -m examples.checkout_recorder.app`
   from this package. The local listener defaults to `127.0.0.1:8852`.
   Use `WEBHOOK_BIND_ADDRESS` to change it and `/readyz` to check binding readiness.

The local integration test runs against a real Dex server using signed fixture deliveries.
Run `uv run pytest -q examples/checkout_recorder/integration_test.py` with `DEX_FLOW_SERVICE_ADDRESS` set to that server.

Generate the recorder's Flow Definition Graph from the package directory after installing dependencies.

```sh
dexcli visualize examples/checkout_recorder/flow.py --language python --schema-version 2.0 \
  --lint app --open=false --json --out /tmp/stripe-python-recorder --python .venv/bin/python
```
