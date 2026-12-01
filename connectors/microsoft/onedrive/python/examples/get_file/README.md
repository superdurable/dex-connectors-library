# Read and manage OneDrive items

This Flow uses the static `onedrive-files` connection and the `getFile` Query. Configure the connection in Dex Web with the [Microsoft authorization guide](../../../README.md#authorization), then run `uv run python -m examples.get_file.worker` from `python/`. Start a Flow with `uv run python -m examples.get_file.start onedrive-file-1 examples/get_file/input.example.json`. Set `DEX_FLOW_SERVICE_ADDRESS` when Dex uses a nondefault port.

The Flow stores the returned metadata in a Dex Attribute. An unwired optional branch fails the Flow. The integration test runs this Flow through a real Dex Worker and Client with an inert Graph stand-in; live Microsoft authorization remains unverified.

The Worker also registers four [item management Flows](items.py). Use the source drive and item IDs to queue a copy to a unique name in an existing folder. The queued result confirms acceptance. Rename and move take an existing item ID and set its name or parent. Delete sends an item to the recycle bin and succeeds if it is already absent. The integration test uses sample inputs to run each Flow against a local Graph stand-in. With `DEX_FLOW_SERVICE_ADDRESS` set, run `uv run pytest examples/get_file/integration_test.py`.

Generate the copy Flow graph with `dexcli visualize examples/get_file/items.py --flow OneDriveCopyFilePython --python .venv/bin/python --schema-version 2.0 --lint app --json --out - --open=false`.
