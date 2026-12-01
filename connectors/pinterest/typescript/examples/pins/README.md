# Pin discovery Flow (TypeScript)

This runnable Flow calls `listPins` through the static `pinterest` Dex Web connection. Configure OAuth in the [connector guide](../../../README.md), run `npm run example:worker`, then `npm run example:start`. The result is stored in a declared Attribute.

For local FDG 2.0 generation, link this unreleased package under `node_modules/@superdurable/connector-pinterest`, then run `dexcli visualize examples/pins/flow.ts --schema-version 2.0 --lint app --json --out /tmp/pinterest-typescript-fdg --open=false` from the TypeScript package directory.

With `dexcli dev` running, `npm run test:integration` exercises the Flow through a real Dex Worker and Client against a local provider fixture. Live Pinterest authorization has not been verified.

The same Worker also registers these read Flows. Page queries accept an optional `pageSize` and `bookmark`.

| Flow | Required input | Result |
| --- | --- | --- |
| [PinterestGetBoardTypeScript](getBoard.ts) | `boardId` | `Board` |
| [PinterestGetPinTypeScript](getPin.ts) | `pinId` | `Pin` |
| [PinterestListBoardsTypeScript](listBoards.ts) | None | `BoardsPage` |
| [PinterestListBoardPinsTypeScript](listBoardPins.ts) | `boardId` | `PinsPage` |
| [PinterestListBoardSectionsTypeScript](listBoardSections.ts) | `boardId` | `BoardSectionsPage` |
| [PinterestListBoardSectionPinsTypeScript](listBoardSectionPins.ts) | `boardId`, `sectionId` | `PinsPage` |
