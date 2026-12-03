# GitHub project items Flow

This Flow adds one issue or pull request to a GitHub Project, sets the requested fields on its item by field name, and reads the item back with every field value. It uses the static Dex Web connection name `github-project-items`, which must use the **GitHub OAuth, projects and repository issues** (`github-oauth-projects`) method.

1. `AddGitHubProjectItem` adds the content named by `contentUrl` to the project that `owner` and `projectNumber` name. GitHub returns the existing item when the content is already on the project, so a repeated Step or a second run adds nothing new.
2. `SetGitHubProjectItemField` sets each entry of `fieldUpdates` in order. Each entry names a `fieldName` and sets exactly one of `text`, `number`, `date` (`YYYY-MM-DD`), and `singleSelectOptionName`, or sets `clear: true`. A field update is absolute, so a retried Step sends the same value again.
3. `ListGitHubProjectItems` reads the project's items 50 per page and follows `nextCursor` for at most 3 pages. `RecordGitHubProjectItems` completes as `completed` with the added item, its content, and its text, number, date, single select, and iteration values by field name, including values edited by hand, or as `itemNotListed` when the first 150 items do not include it.

Only the `added`, `updated`, and `listed` branches are wired; any other branch, such as `fieldNotFound`, `optionNotFound`, `fieldTypeMismatch`, or `insufficientScope` on another method, fails the Flow. The `github-project-items-report` Attribute records the request, the added item, each updated field, and the item as the project lists it.

## Run

1. Start at [GitHub Developer settings](https://github.com/settings/developers), open **OAuth Apps**, register the exact Dex redirect URI, and copy the client ID and secret. In Dex Web **Connections**, select `github / github-project-items`, choose the **GitHub OAuth, projects and repository issues** method, enter the client ID and secret, and authorize. Dex requests `project`, `repo`, and `offline_access`; `project` reads and writes every project the account can reach, and `repo` reads the issues and pull requests in private repositories.
2. Create or pick a project at `https://github.com/users/YOUR-LOGIN/projects` or `https://github.com/orgs/YOUR-ORGANIZATION/projects`; its URL ends with the project number. Edit `input.example.json` so the owner, project number, issue URL, field names, and option names match it.
3. Start a Dex development server and set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address.
4. In this package, run `npm ci`, then `npm run example:project-items` for the Worker. In another terminal run `npm run example:project-items:start -- examples/project-items/input.example.json`. Running the start command again returns the same item. Remove the test item from the project afterwards.

No token belongs in the input or source files.

`npm run test:integration` runs the same Flow through a real Dex Worker and Client with a local stand-in for GitHub's GraphQL endpoint. It covers an item added to a project that already holds 60 items, four field updates by name, and the values read back from the second page; a second run that gets the same item; a field update GitHub applied but answered with `502`, whose Step retry sends the same value again; an unknown field name that fails the Flow without any field write; and a failure without any request on a `github-oauth-repository` connection. Live GitHub authorization and API behavior have not been verified by that test.
