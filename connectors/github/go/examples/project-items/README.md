# GitHub project items example

This operation-only example adds one issue or pull request to a GitHub Project,
sets the requested fields on its item, and reads the item back with every field
value:

1. `AddProjectItem` adds the content named by `contentUrl` to the project that
   `owner` and `projectNumber` name. GitHub returns the existing item when the
   content is already on the project, so a repeated Step or a second run adds
   nothing new;
2. `SetItemField` sets each entry of `fieldUpdates` in order, naming the field
   and any single select option by name. Each entry sets exactly one of `text`,
   `number`, `date` (YYYY-MM-DD), and `singleSelectOptionName`, or sets
   `clear: true`; and
3. `ListProjectItems` reads the project's items 50 per page, follows
   `nextCursor` for at most 3 pages, and completes with the added item, its
   content, and its text, number, date, single select, and iteration values by
   field name, including values someone edited by hand in GitHub.

The `github-project-items-report` Attribute records the request, the added
item, each updated field, and the item as the project lists it, because a
Connector branch target receives only the current operation Result. The
summary and display RPCs read it for Dex Web. The run completes as `completed`
when the item is listed, or as `itemNotListed` when the first 150 items do not
include it.

The example wires only the `added`, `updated`, and `listed` branches. An
unwired optional branch fails the Flow, such as `fieldNotFound` for a field
name the project lacks, `optionNotFound` for a single select option it lacks,
`fieldTypeMismatch` for text sent to a number field, or `insufficientScope` on a
connection that does not use the `github-oauth-projects` method. Setting a
field is an absolute update, so a retried Step sends the same value again.

The Flow sets its type to `GitHubProjectItems` and names each application Step
explicitly, so Dex Web **Start Flow** starts the types written in the Flow
Definition Graph. The start Step keeps a `WaitFor` that returns at once,
because Dex Web Start Flow invokes `WaitFor` on the start Step.

## Release baseline

- GitHub Connector `v0.26.0`
- dexcli `v1.47.3` or a later stable release

## 1. Prepare a clean local test project

Dex Web configures a connection only for an exact released Connector module.
Create a separate project that consumes the release, then copy the Flow source
so dexcli analyzes it as an application dependency:

```bash
mkdir github-project-items-e2e
cd github-project-items-e2e
mkdir -p flow build

curl -fsSL \
  https://raw.githubusercontent.com/superdurable/dex-connectors-library/refs/tags/connectors/github/go/v0.26.0/connectors/github/go/examples/project-items/flow/workflow.go \
  -o flow/workflow.go

go mod init example.com/github-project-items-e2e
go mod edit -go=1.24.0
go get github.com/superdurable/dex-connectors-library/connectors/github/go@v0.26.0
go mod tidy
```

Generate the Flow Definition Graph used by Dex Web:

```bash
dexcli visualize ./flow/workflow.go \
  --schema-version 2.0 \
  --json \
  --out ./build/github-project-items
```

The command must finish without blocking diagnostics and create
`build/github-project-items.json` with `"valid": true`.

## 2. Start Dex

```bash
dexcli dev \
  --flow-rendering-dir "$PWD/build"
```

Record the Dex Web URL and Dex Server address that dexcli prints. With the
default ports they are `http://127.0.0.1:8802` and `127.0.0.1:8801`.

## 3. Create a GitHub OAuth App

In GitHub, open <https://github.com/settings/developers>, then **OAuth Apps**,
and choose **New OAuth App**:

- **Homepage URL**: the Dex Web URL, such as `http://127.0.0.1:8802`;
- **Authorization callback URL**: the Dex Web URL followed by
  `/api/v2/connector-oauth/callback`, such as
  `http://127.0.0.1:8802/api/v2/connector-oauth/callback`.

Register the app, then generate a client secret. The `github-oauth-projects`
method requests `project repo offline_access`. `project` reads and writes every
GitHub Project the authorizing account can reach, and `repo` reads the issues
and pull requests those projects hold in private repositories; GitHub OAuth
Apps have no narrower scopes for these. When the project belongs to an
organization that restricts OAuth App access, an organization owner approves
the app under the organization's **Settings** > **Third-party Access** >
**OAuth app policy**.

## 4. Configure the connection in Dex Web

Open **Connections** and select `github / github-project-items`. It lists the
`addProjectItem`, `setProjectItemField`, and `listProjectItems` uses. Choose
the **GitHub OAuth, projects and repository issues** method, enter the OAuth
client ID and secret, leave the configuration defaults, and choose
**Authorize**. Approve the `project` and `repo` scopes on GitHub. After GitHub
returns to Dex Web, the connection status should be **Ready**. The other
methods cannot reach projects: the run fails at `AddProjectItem` with
`insufficientScope` and sends nothing.

## 5. Run the Worker

The Worker reads the `DEX_PROJECT_*` project configuration environment
described in [project configuration](../../../../../sdkgo/projectconfig/README.md);
Dex Web writes that configuration when you save the connection.

```bash
export DEX_FLOW_SERVICE_ADDRESS="127.0.0.1:8801"

GOWORK=off go run \
  github.com/superdurable/dex-connectors-library/connectors/github/go/examples/project-items@v0.26.0
```

Set `DEX_BLOB_CACHE_DIR` to move its blob cache. If Dex is unreachable, the
Worker logs `dex server unavailable; retrying` with a delay that grows to 30
seconds and starts once Dex answers.

## 6. Start the Flow

Create or pick a project at <https://github.com/users/YOUR-LOGIN/projects> or
<https://github.com/orgs/YOUR-ORGANIZATION/projects>; its URL ends with the
project number. Add the fields you want to set in the project's settings. In
Dex Web, open the `GitHubProjectItems` Flow, choose **Start Flow**, and enter
the project, an issue the authorizing account can read, and field values that
match the project's field names and options:

```json
{
  "owner": "octocat",
  "projectNumber": 1,
  "contentUrl": "https://github.com/octocat/hello-world/issues/42",
  "fieldUpdates": [
    {"fieldName": "Status", "singleSelectOptionName": "In Progress"},
    {"fieldName": "Target date", "date": "2026-04-30"}
  ]
}
```

Open the run and follow it to **Completed**. The display shows `completed` with
the item and its values. Change a field of the item by hand in GitHub, then
start the Flow again with a new Flow ID and no `fieldUpdates`: it returns the
same item with the value you edited. Remove the test item from the project
afterwards.

## Verify from the repository

The example tests run from the Connector's `go` directory:

```bash
GOWORK=off go test -race ./examples/project-items/...
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 \
  GOWORK=off go test -tags=integration ./examples/project-items/flow/...
```

The integration tests use a real Dex Server and a local fake of GitHub's
GraphQL endpoint. They verify an item added to a project that already holds 60
items, four field updates by name, and the item's values read back from the
second page; a second run with the same issue that gets the same item; a field
update that GitHub applied but answered with `502`, whose Step retry sends the
same value again; an unknown field name that fails the Flow without any field
write; and a Flow failure without any request on a `github-oauth-repository`
connection. A mock test runs the same Flow on a `githubmock` connection, finds
the default item on the first page, follows all three default pages for an
item that is not listed, and fails the Flow with a scripted `fieldNotFound`.

Before `v0.26.0` is published, build a local release artifact from the
repository root and pass its directory to dexcli:

```bash
mkdir -p /tmp/github-release
go run ./cmd/connectorctl release-artifact \
  --manifest connectors/github/connector.yaml \
  --module-path github.com/superdurable/dex-connectors-library/connectors/github/go \
  --version v0.26.0 --tag connectors/github/go/v0.26.0 \
  --source-sha "$(git rev-parse HEAD)" \
  --output /tmp/github-release/connector-release.json \
  --digest-output /tmp/github-release/connector-release.json.sha256
dexcli dev --flow-rendering-dir "$PWD/build" --connector-release-override github=/tmp/github-release
```

The test project must still resolve `connectors/github/go@v0.26.0` without a
`replace`, as the compatibility gate does with a local module proxy.
