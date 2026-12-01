# Miro for Rust

The Rust crate exposes the five read operations. Build Steps with the
operation-specific factories and bind them to a project connection with
`Client::from_project`. The Worker resolves the Miro token when each Step runs.

| Operation | Factory | Result |
| --- | --- | --- |
| `getBoard` | `new_get_board_step` | Board ID and title |
| `listBoards` | `new_list_boards_step` | Board IDs and titles, offset, and total |
| `listBoardItems` | `new_list_board_items_step` | Items and the next cursor |
| `getBoardItem` | `new_get_board_item_step` | Item ID, type, and any visible text or HTML |
| `listBoardMembers` | `new_list_board_members_step` | Member IDs and roles, offset, and total |

A resource lookup returns `notFound` for an absent or inaccessible board
or item. The operations retry rate limits, temporary provider errors, and
interrupted requests. When listing items, pass the returned cursor to fetch
the next page. An empty cursor ends pagination.

## Run a Flow

In Dex Web **Connections**, add a Miro connection named `miro` and use
the [connection guide](../README.md) to authorize a token with `boards:read`.
Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file from Dex Web for a
local project, or set the hosted project's `DEX_PROJECT_*` environment.
Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex Flow service address.

Run the example Worker with `cargo run --example <example>` from this
directory. Start its Flow with the inputs below. Use board and item IDs
from your own Miro team.

| Example | Flow type | Input |
| --- | --- | --- |
| `get_board` | `RustMiroGetBoard` | `{"boardId":"uXjVOD6LSME="}` |
| `list_boards` | `RustMiroListBoards` | `{"query":"planning","offset":0,"limit":10}` |
| `list_board_items` | `RustMiroListBoardItems` | `{"boardId":"uXjVOD6LSME=","limit":10}` |
| `get_board_item` | `RustMiroGetBoardItem` | `{"boardId":"uXjVOD6LSME=","itemId":"item-1"}` |
| `list_board_members` | `RustMiroListBoardMembers` | `{"boardId":"uXjVOD6LSME=","offset":0,"limit":10}` |

Export the FDG 2.0 graph for any example by substituting its source and
Flow type in this command.

```sh
dexcli visualize examples/get_board.rs --language rust --flow RustMiroGetBoard --schema-version 2.0 --lint app --open=false --json --out /tmp/miro-get-board
```

`cargo test --locked --test conformance` replays Go's Miro recordings.
Start Dex with `dexcli dev -open=false` and run
`cargo test --locked --examples -- --ignored` to exercise all five examples
against the local HTTP fixture, including recovery after an HTTP 503.
