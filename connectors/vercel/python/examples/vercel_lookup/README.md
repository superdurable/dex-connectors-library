# Vercel Python examples

The Worker uses the static `vercel` connection. From the Python package directory, run `uv run python -m examples.vercel_lookup.worker`. Start `VercelLookup` with an optional `teamId` to list the team's deployments. [Connection setup](../../../README.md)

## Resource Flows

The same Worker registers the Flows below. Start each with the matching typed input and a unique Flow ID. Use disposable projects, deployments, and domains for any live write checks. [Sample inputs and outputs](../../../../../conformance/connectors/vercel/scenarios.json)

| Flow | Input type |
| --- | --- |
| `VercelCancelDeploymentPython` | `CancelDeploymentInput` |
| `VercelDeleteDeploymentPython` | `DeleteDeploymentInput` |
| `VercelListProjectsPython` | `ListProjectsInput` |
| `VercelGetProjectPython` | `GetProjectInput` |
| `VercelCreateProjectPython` | `CreateProjectInput` |
| `VercelUpdateProjectPython` | `UpdateProjectInput` |
| `VercelDeleteProjectPython` | `DeleteProjectInput` |
| `VercelListProjectDomainsPython` | `ListProjectDomainsInput` |
| `VercelGetProjectDomainPython` | `ProjectDomainInput` |
| `VercelAddProjectDomainPython` | `ProjectDomainInput` |
| `VercelUpdateProjectDomainPython` | `UpdateProjectDomainInput` |
| `VercelRemoveProjectDomainPython` | `ProjectDomainInput` |
| `VercelVerifyProjectDomainPython` | `ProjectDomainInput` |

Generate a strict Flow graph from the package directory. Replace the Flow name to check another operation.

```sh
dexcli visualize examples/vercel_lookup/operations.py --flow VercelCreateProjectPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/vercel-create-project-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run `uv run pytest examples/vercel_lookup/resource_integration_test.py` from the package directory. The test uses synthetic credentials and Go-recorded responses. It verifies 503 recovery for project creation and domain assignment and preserves exact deployment timestamps and pagination cursors.
