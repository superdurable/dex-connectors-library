# WordPress TypeScript provider operations

`PostCreationFlow` creates a draft or published post. `PostLookupFlow` reads one published post, and `PostListFlow` reads a page. All use the static Dex Web connection name `wordpress`.

Install dependencies with `npm ci`, configure the WordPress connection in Dex Web, and run `npm run example:worker` with `DEX_FLOW_SERVICE_ADDRESS` set. Start each Flow with its matching generated input type. The application password remains in Dex credentials.

Generate strict FDG 2.0 graphs from this package directory:

```bash
dexcli visualize examples/provider-operations/post-creation-flow.ts --schema-version 2.0 --json --out /tmp/wordpress-typescript-create-fdg --lint app
dexcli visualize examples/provider-operations/post-lookup-flow.ts --schema-version 2.0 --json --out /tmp/wordpress-typescript-lookup-fdg --lint app
dexcli visualize examples/provider-operations/post-list-flow.ts --schema-version 2.0 --json --out /tmp/wordpress-typescript-list-fdg --lint app
```

Start each resource Flow with the matching generated input type. The provider scenarios contain example inputs. [Go-recorded WordPress scenarios](../../../../../conformance/connectors/wordpress/scenarios.json)

| Flow | Operation | Input type |
| --- | --- | --- |
| `WordPressUpdatePostTypeScript` | Replace the editorial fields of a WordPress post. | `UpdatePostInput` |
| `WordPressDeletePostTypeScript` | Move a WordPress post to Trash. | `DeletePostInput` |
| `WordPressCreatePageTypeScript` | Create a WordPress page. | `CreatePageInput` |
| `WordPressGetPageTypeScript` | Read one WordPress page by ID. | `GetPageInput` |
| `WordPressListPagesTypeScript` | List one WordPress page of pages. | `ListPagesInput` |
| `WordPressUpdatePageTypeScript` | Replace the editorial fields of a WordPress page. | `UpdatePageInput` |
| `WordPressDeletePageTypeScript` | Move a WordPress page to Trash. | `DeletePageInput` |
| `WordPressGetUserTypeScript` | Read a WordPress user summary. | `GetUserInput` |
| `WordPressListUsersTypeScript` | List one page of WordPress user summaries. | `ListUsersInput` |
| `WordPressUpdateUserTypeScript` | Replace the display name of a WordPress user. | `UpdateUserInput` |

To generate a strict FDG 2.0 graph for page creation, run the command below from the package directory. Replace the Flow name to check the other resource Flows.

```bash
dexcli visualize examples/provider-operations/operations.ts --flow WordPressCreatePageTypeScript --schema-version 2.0 --lint app --json --out /tmp/wordpress-create-page-fdg --open=false
```

Integration tests run against a real Dex server and a local HTTP server with Go-recorded WordPress responses. Live WordPress authorization and provider behavior remain unverified.
