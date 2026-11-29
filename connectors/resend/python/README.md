# Resend connector for Python

Install with `pip install dex-connector-resend==0.3.0`. The package requires
`dex-connectors-sdk==0.1.0` and `dex-python-sdk>=1.28.0`, and implements
the `sendEmail` and `sendBatchEmails` Mutations, 41 resource Mutations and 58 resource Queries. The [operation list](../README.md#resource-queries-by-language) lists the supported resources and documents the branches for deletion, verification, cancellation, publication and stopping an automation.

## Sending and reading one email

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `sendEmail` | `new_send_email_step` | `sent` | `providerRejected`, `invalidResponse`, `defect` |
| `getEmail` | `new_get_email_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |

`sendEmail` sends the stable Dex call ID in `Idempotency-Key`. Resend keeps
keys for 24 hours; the default one-hour retry budget stays within that window,
so keep any per-Step retry override shorter than 24 hours. The write is
declared `repeatOnUnknown: safe`: every 409 retries with the same key, and only
HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 selects `providerRejected`.
408, 429, 5xx, any other status, a malformed or oversized answer, and transport
failures retry.

## Authorization

Create a Dex Web connection named `resend` as described in the
[connector README](../README.md#authorization). The API key travels only in the
`Authorization` header and is resolved anew for every attempt.

## Example

[`examples/welcome_email`](examples/welcome_email/flow.py) checks the request,
sends it with `new_send_email_step`, and records the Resend email ID. Run the
Worker with `uv run python -m examples.welcome_email.worker` after
`dexcli dev` has loaded a project containing the `resend` connection.

## Tests

`resendmock.Mock` exposes a script for every supported operation and uses each
manifest mock as its default response. Run `uv run pytest tests` for provider parity and manifest contract
checks.

## Resource queries

The [resource Worker](examples/resource_queries/worker.py) registers 112 Flows against the Dex Web connection named `resend`. Run `uv run python -m examples.resource_queries.worker` from this directory. For example, `PythonResendGetContact` accepts a contact ID or email in `idOrEmail`; `PythonResendListEmailAttachments` accepts `emailId` and optional pagination. Successful Flows return the projected resource or page.

With a local Dex service available at `DEX_FLOW_SERVICE_ADDRESS`, run `uv run pytest examples/resource_queries/integration_test.py` to test every query over HTTP through a provider retry. To inspect a graph from the checkout, run `dexcli visualize examples/resource_queries/get_contact.py --python .venv/bin/python --language python --schema-version 2.0 --lint app --open=false`.

The [batch delivery Flow](examples/resource_queries/send_batch_emails.py) submits up to 100 messages and returns the IDs in input order. Each batch message accepts 1–50 recipients. Both delivery operations reuse the provider idempotency key on retry.
