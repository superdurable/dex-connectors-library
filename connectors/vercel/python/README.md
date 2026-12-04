# Vercel connector for Python

Install with `pip install dex-connector-vercel==0.2.0`. The package requires `dex-connectors-sdk==0.12.0` and `dex-python-sdk>=1.28.0`. It supports all 15 connector operations, including deployments, projects, and project domains. [Operations and branches](../README.md)

Custom connections using `new_connection_with_operations` must bind the 13 added handlers. Project creation and domain assignment each allow up to three possibly effective sends and select `uncertain` if Vercel never confirms the write.

The deployment reads accept an optional `team_id`. Blank uses the personal account.
`getDeployment` takes a deployment ID or hostname and needs a `uid` or `id` in
the response. 408, 409, 429, 5xx, and transport failures retry. On
`getDeployment`, HTTP 404 selects `notFound`; other non-200 responses select
`providerRejected` with authentication, authorization, not-found, or
validation failure kinds.

## Authorization

Create a Dex Web connection named `vercel` as described in the
[connector README](../README.md#authorization). The access token travels only
in the `Authorization: Bearer` header and is resolved for every attempt.

## Example

The Worker registers the deployment lookup and the 13 new resource Flows. [Runnable Flows](examples/vercel_lookup/README.md) Run the Worker with
`uv run python -m examples.vercel_lookup.worker` after `dexcli dev` has loaded
a project containing the `vercel` connection.

## Tests

`vercelmock.Mock` scripts the operations and defaults to the manifest answers.
Run `uv run pytest tests` for provider parity and manifest contract checks.

Local Dex integration runs all 13 new Flows with a stand-in provider. Live Vercel authorization and provider behavior remain unverified.
