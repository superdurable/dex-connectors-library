# Vercel deployment lookup

Create a Dex Web connection named `vercel`, using a Vercel access token from [Account Settings > Tokens](https://vercel.com/account/tokens). From this package directory, run `npm ci` and `npm run build`.

Start a local Dex stack with `dexcli dev`, then run `npm run example:lookup` for the Worker. In another terminal, run `npm run example:lookup:start -- examples/vercel-lookup/input.example.json`. Set `DEX_FLOW_SERVICE_ADDRESS` when Dex uses a nondefault gRPC port. The input contains a deployment ID or hostname and may include `teamId`.

The Flow persists the nonsecret lookup input and deployment result. A provider rejection, missing deployment, malformed response, or local defect selects an unwired optional branch and fails the Flow.

Build the package and make its package import available for strict Flow analysis.

```sh
npm run build
npm install --prefix examples/vercel-lookup --no-save --no-package-lock --ignore-scripts .
```

## Resource Flows

The same Worker registers the Flows below. Start each with the matching typed input and a unique Flow ID. Use disposable projects, deployments, and domains for any live write checks. [Sample inputs and outputs](../../../../../conformance/connectors/vercel/scenarios.json)

| Flow | Input type |
| --- | --- |
| `VercelCancelDeploymentTypeScript` | `CancelDeploymentInput` |
| `VercelDeleteDeploymentTypeScript` | `DeleteDeploymentInput` |
| `VercelListProjectsTypeScript` | `ListProjectsInput` |
| `VercelGetProjectTypeScript` | `GetProjectInput` |
| `VercelCreateProjectTypeScript` | `CreateProjectInput` |
| `VercelUpdateProjectTypeScript` | `UpdateProjectInput` |
| `VercelDeleteProjectTypeScript` | `DeleteProjectInput` |
| `VercelListProjectDomainsTypeScript` | `ListProjectDomainsInput` |
| `VercelGetProjectDomainTypeScript` | `ProjectDomainInput` |
| `VercelAddProjectDomainTypeScript` | `ProjectDomainInput` |
| `VercelUpdateProjectDomainTypeScript` | `UpdateProjectDomainInput` |
| `VercelRemoveProjectDomainTypeScript` | `ProjectDomainInput` |
| `VercelVerifyProjectDomainTypeScript` | `ProjectDomainInput` |

Generate a strict Flow graph from the package directory. Replace the Flow name to check another operation.

```sh
dexcli visualize examples/vercel-lookup/operations.ts --flow VercelCreateProjectTypeScript --schema-version 2.0 --lint app --json --out /tmp/vercel-create-project-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run `npm run test:integration` from the package directory. The test uses synthetic credentials and Go-recorded responses. It verifies 503 recovery for project creation and domain assignment and preserves exact deployment timestamps and pagination cursors.
