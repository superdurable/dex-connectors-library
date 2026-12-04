# Netlify connector for Python

Install with `pip install dex-connector-netlify==0.2.0`. The package requires
`dex-connectors-sdk==0.1.0` and `dex-python-sdk>=1.28.0`, and implements the
four read-only Queries and two repeat-safe Mutations with the same branches,
defaults, and failure classification as the Go module.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `listSites` | `new_list_sites_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `listDeploys` | `new_list_deploys_step` | `listed` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getSite` | `new_get_site_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getDeploy` | `new_get_deploy_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `deleteSite` | `new_delete_site_step` | `deleted` | `notFound`, `providerRejected`, `defect` |
| `cancelDeploy` | `new_cancel_deploy_step` | `cancelled` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |

`listSites` lists every site the token can see; `listDeploys` requires a site
ID. 408, 409, 429, 5xx, and transport failures retry. On `listDeploys`, HTTP
404 selects `notFound`; other non-200 responses select `providerRejected` with
authentication (401), authorization (403), not-found (404), or validation
(400, 422) failure kinds.

## Authorization

Create a Dex Web connection named `netlify` as described in the
[connector README](../README.md#authorization). The personal access token
travels only in the `Authorization: Bearer` header and is resolved for every
attempt.

## Example

[`examples/netlify_lookup`](examples/netlify_lookup/flow.py) lists sites and
records them. Run the Worker with
`uv run python -m examples.netlify_lookup.worker` after `dexcli dev` has loaded
a project containing the `netlify` connection.

The same Worker registers [getSite](examples/netlify_lookup/get_site.py) for a Project ID and [getDeploy](examples/netlify_lookup/get_deploy.py) for a Project ID and deploy ID. [DeleteSite](examples/netlify_lookup/delete_site.py) removes the specified site, and [cancelDeploy](examples/netlify_lookup/cancel_deploy.py) cancels the specified deployment. The writes retry an unconfirmed response within the Step retry policy. A successful site deletion requires an empty HTTP 204 response. A successful cancellation requires HTTP 201 and a valid deploy record.

Generate an FDG from a source file with `uv run dexcli visualize examples/netlify_lookup/get_site.py --python .venv/bin/python --schema-version 2.0 --lint app --json --open=false --out /tmp/netlify-get-site`.

## Tests

`netlifymock.Mock` scripts all six operations and defaults to the manifest answers.
Run `uv run pytest tests` for provider parity and manifest contract checks.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex server and run `uv run pytest examples/netlify_lookup/integration_test.py` to verify retry and completion for the four resource Flows using recorded Netlify responses.
