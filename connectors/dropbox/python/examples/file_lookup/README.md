# Dropbox file Flows for Python

This runnable Flow reads one Dropbox path or stable identifier with the static `dropbox` connection. It saves the returned file or folder identity in an Attribute. The optional branches are unwired and fail the Flow when selected.

From `connectors/dropbox/python`, generate and check the FDG 2.0 graph:

```bash
dexcli visualize examples/file_lookup/flow.py --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/dropbox-python-file-lookup-fdg --open=false
```

After configuring `dropbox / dropbox` in Dex Web as described in the [connector README](../../../README.md), load a Dex project and run `uv run python -m examples.file_lookup.worker`. Start `DropboxGetMetadataPython` with a unique Flow ID and `{"path":"/example.txt"}`. The Worker requires only an outbound Dex connection.

For a mock-backed real Dex check, start `dexcli dev -open=false` and run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8981 uv run pytest examples/file_lookup/integration_test.py`. Live Dropbox authorization remains unverified.

The Worker also registers [five file management Flows](files.py). Search takes a name fragment and an optional folder path. Folder creation accepts an existing folder, and deletion accepts a missing path. Copy and move take a source path or ID and an absolute destination path. Optional branches fail the Flow when unwired.

With `DEX_FLOW_SERVICE_ADDRESS` set, run `uv run pytest examples/file_lookup/integration_test.py` to exercise these Flows through a real Dex Worker and Client with a local Dropbox stand-in. Generate the copy Flow graph with `dexcli visualize examples/file_lookup/files.py --flow DropboxCopyPathPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out - --open=false`.
