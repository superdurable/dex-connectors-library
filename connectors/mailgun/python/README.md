# Mailgun connector for Python

Version 0.2.0 supports account and domain queries and a bounded message send. It requires `dex-connectors-sdk>=0.14.0,<1` and `dex-python-sdk>=1.28.0`.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `getEvents` | `new_get_events_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `listDomains` | `new_list_domains_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `sendMessage` | `new_send_message_step` | `sent` | `providerRejected`, `uncertain`, `defect` |

`getEvents` reads the first page of a sending domain's events (`limit` at most
300); `listDomains` reads one page of domains (`limit` at most 1000, `skip` not
negative) and requires Mailgun's `total_count`. 408, 429, 5xx, and transport
failures retry; other non-200 responses, including 404, select
`providerRejected`.

## Authorization

Create a Dex Web connection named `mailgun` as described in the
[connector README](../README.md#authorization-and-configuration). The private
API key travels only as the HTTP Basic password for user `api` and is resolved
for every attempt.

## Example

[`examples/demo`](examples/demo/flow.py) reads a domain's events and records
them. Run the Worker with `uv run python -m examples.demo.worker` after
`dexcli dev` has loaded a project containing the `mailgun` connection.

The same Worker registers [MailgunSendMessagePython](examples/demo/send_message.py). Start that Flow with an authorized sender address, verified domain, consenting recipient, subject, and plain-text body. The Flow returns the queued provider ID. A lost reply can lead to a duplicate email within the configured send cap.

## Tests

`mailgunmock.Mock` includes the manifest answers for both Queries and the send Mutation.
Run `uv run pytest tests` for provider parity and manifest contract checks.

When upgrading from 0.1, custom operation bindings must also supply `send_message` to `new_connection_with_operations`. The standard client and manifest mock supply all three operations.
