# WordPress Python examples

The Worker registers the post creation, lookup, and listing Flows and the resource Flows below. All use the static Dex Web connection name `wordpress`.

From the Python package directory, install dependencies with `uv sync` and set `DEX_FLOW_SERVICE_ADDRESS` to your Dex server. Configure the WordPress connection in Dex Web, then run `uv run python -m examples.worker`. Keep the application password in Dex credentials.

Start each resource Flow with the matching generated input type. The provider scenarios contain example inputs. [Go-recorded WordPress scenarios](../../../../conformance/connectors/wordpress/scenarios.json)

| Flow | Operation | Input type |
| --- | --- | --- |
| `WordPressUpdatePostPython` | Replace the editorial fields of a WordPress post. | `UpdatePostInput` |
| `WordPressDeletePostPython` | Move a WordPress post to Trash. | `DeletePostInput` |
| `WordPressCreatePagePython` | Create a WordPress page. | `CreatePageInput` |
| `WordPressGetPagePython` | Read one WordPress page by ID. | `GetPageInput` |
| `WordPressListPagesPython` | List one WordPress page of pages. | `ListPagesInput` |
| `WordPressUpdatePagePython` | Replace the editorial fields of a WordPress page. | `UpdatePageInput` |
| `WordPressDeletePagePython` | Move a WordPress page to Trash. | `DeletePageInput` |
| `WordPressGetUserPython` | Read a WordPress user summary. | `GetUserInput` |
| `WordPressListUsersPython` | List one page of WordPress user summaries. | `ListUsersInput` |
| `WordPressUpdateUserPython` | Replace the display name of a WordPress user. | `UpdateUserInput` |

To generate a strict FDG 2.0 graph for page creation, run the command below from the package directory. Replace the Flow name to check the other resource Flows.

```bash
dexcli visualize examples/operations.py --flow WordPressCreatePagePython --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/wordpress-create-page-fdg --open=false
```

Integration tests run against a real Dex server and a local HTTP server with Go-recorded WordPress responses. Live WordPress authorization and provider behavior remain unverified.
