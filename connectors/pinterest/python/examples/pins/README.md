# Pin discovery Flow (Python)

This runnable Flow calls `listPins` through the static `pinterest` Dex Web connection. Configure OAuth in the [connector guide](../../../README.md), then run `uv run python -m examples.pins.worker` from the Python package directory. The result is stored in a declared Attribute.

Run `dexcli visualize python/examples/pins/flow.py --schema-version 2.0 --lint app --json --python python/.venv/bin/python --out /tmp/pinterest-python-fdg --open=false` from the connector directory. With `dexcli dev` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/pins/integration_test.py` from the Python package directory to verify the real Worker and Client path against a local provider fixture. Live Pinterest authorization has not been verified.

The same Worker registers these Flows. Use the returned bookmark to request the next page.

| Flow type | Required input | Result |
| --- | --- | --- |
| [PinterestGetBoardPython](get_board.py) | `boardId` | Board ID and name |
| [PinterestGetPinPython](get_pin.py) | `pinId` | Pin ID, board ID, and title |
| [PinterestListBoardsPython](list_boards.py) | None | Owned boards |
| [PinterestListBoardPinsPython](list_board_pins.py) | `boardId` | Pins on the board |
| [PinterestListBoardSectionsPython](list_board_sections.py) | `boardId` | Section IDs and names |
| [PinterestListBoardSectionPinsPython](list_board_section_pins.py) | `boardId`, `sectionId` | Pins in the section |
