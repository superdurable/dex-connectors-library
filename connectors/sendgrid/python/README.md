# SendGrid connector for Python

Install with `pip install dex-connector-sendgrid==0.2.0`. The package requires `dex-connectors-sdk==0.12.0` and `dex-python-sdk>=1.28.0`. It supports all 13 operations and replays their Go-recorded provider scenarios. [Operations and branches](../README.md)

Custom connections using `new_connection_with_operations` must bind the 11 added handlers. List creation confirms a saved provider ID before another send. Mail submission reports acceptance on HTTP 202. The default send cap for both operations is three.

`getStats` reads `/v3/stats` for an inclusive `YYYY-MM-DD` range (a blank end
date means today) and sums request and delivered counts across each day's
categories. `listTemplates` reads one page of `/v3/templates` for the
`dynamic` (default) or `legacy` generation with a page size from 1 through 200
(zero means 100), and extracts the next page token from the provider's
next-page URL.

Both reads retry on 408, 429, 5xx, and transport failures. Other non-200 statuses select `providerRejected`.

## Authorization

Create a Dex Web connection named `sendgrid` as described in the
[connector README](../README.md#authorization-and-configuration). The API key
travels only in the `Authorization: Bearer` header and is resolved for every
attempt.

## Example

The example Worker registers the global statistics Flow and 11 new resource Flows. [Runnable Flows](examples/demo/README.md) Run the Worker with `uv run python -m examples.demo.worker`
after `dexcli dev` has loaded a project containing the `sendgrid` connection.

## Tests

`sendgridmock.Mock` scripts all operations and defaults to the manifest
answers. Run `uv run pytest tests` for provider parity and manifest contract
checks.
