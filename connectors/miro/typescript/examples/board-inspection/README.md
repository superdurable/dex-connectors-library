# Miro TypeScript board inspection

The Worker registers all five read-only Flows through the static `miro` connection. Each Flow persists the selected result and returns it on completion. Optional branches are unwired and fail the Flow when selected. Configure the secret `access_token` in Dex Web Connections. [Miro connection setup](../../../README.md)

| Flow type | Example start input |
| --- | --- |
| [MiroBoardInspectionTypeScript](flow.ts) | `{"boardId":"uXjVOD6LSME="}` |
| [MiroListBoardsTypeScript](list-boards.ts) | `{"query":"planning","offset":0,"limit":20}` |
| [MiroListBoardItemsTypeScript](list-board-items.ts) | `{"boardId":"uXjVOD6LSME=","limit":10}` |
| [MiroGetBoardItemTypeScript](get-board-item.ts) | `{"boardId":"uXjVOD6LSME=","itemId":"item-1"}` |
| [MiroListBoardMembersTypeScript](list-board-members.ts) | `{"boardId":"uXjVOD6LSME=","offset":0,"limit":20}` |

From `connectors/miro/typescript`, run `npm run example:worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev -open=false` service. Start the chosen Flow in Dex Web with a unique Flow ID or run `npm run example:start -- <board-id>` to start the board lookup. For live reads, use a board ID from a Miro board URL you can access and an item ID returned by `listBoardItems`. Omit `query` to list accessible boards and omit `cursor` to start at the first item page.

Install dependencies, run the Go replay, and exercise all five Flows with real Dex and a local Miro HTTP fixture.

```sh
npm ci
npm run check
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration
```

To generate and lint FDG 2.0 from the checkout, link the built local connector package into `node_modules` so Dex CLI resolves its generated descriptor.

```sh
ln -s ../.. node_modules/@superdurable/connector-miro
for pair in flow:BoardInspection list-boards:ListBoards list-board-items:ListBoardItems get-board-item:GetBoardItem list-board-members:ListBoardMembers; do
  dexcli visualize "examples/board-inspection/${pair%:*}.ts" --language typescript \
    --flow "Miro${pair#*:}TypeScript" --typescript-compiler node_modules/typescript \
    --schema-version 2.0 --lint app --open=false --json --out "/tmp/miro-typescript-${pair%:*}"
done
```
