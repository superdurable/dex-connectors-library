# Miro Python board inspection

The Worker registers all five read-only Flows through the static `miro` connection. Each Flow persists the selected result and returns it on completion. Optional branches are unwired and fail the Flow when selected. Configure the secret `access_token` in Dex Web Connections. [Miro connection setup](../../../README.md)

| Flow type | Example start input |
| --- | --- |
| [MiroBoardInspectionPython](flow.py) | `{"boardId":"uXjVOD6LSME="}` |
| [MiroListBoardsPython](list_boards.py) | `{"query":"planning","offset":0,"limit":20}` |
| [MiroListBoardItemsPython](list_board_items.py) | `{"boardId":"uXjVOD6LSME=","limit":10}` |
| [MiroGetBoardItemPython](get_board_item.py) | `{"boardId":"uXjVOD6LSME=","itemId":"item-1"}` |
| [MiroListBoardMembersPython](list_board_members.py) | `{"boardId":"uXjVOD6LSME=","offset":0,"limit":20}` |

From `connectors/miro/python`, run `uv run python -m examples.board_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev -open=false` service. Start the chosen Flow in Dex Web with a unique Flow ID. For live reads, use a board ID from a Miro board URL you can access and an item ID returned by `listBoardItems`. Omit `query` to list accessible boards and omit `cursor` to start at the first item page.

Run the Go replay and the five real Dex tests against a local Miro HTTP fixture.

```sh
uv run --locked pytest -q
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run --locked pytest examples/board_inspection/integration_test.py -q
```

Generate and lint FDG 2.0 for each Flow after running `uv sync --locked`.

```sh
for pair in flow:BoardInspection list_boards:ListBoards list_board_items:ListBoardItems get_board_item:GetBoardItem list_board_members:ListBoardMembers; do
  dexcli visualize "examples/board_inspection/${pair%:*}.py" --language python \
    --flow "Miro${pair#*:}Python" --python .venv/bin/python --schema-version 2.0 \
    --lint app --open=false --json --out "/tmp/miro-python-${pair%:*}"
done
```
