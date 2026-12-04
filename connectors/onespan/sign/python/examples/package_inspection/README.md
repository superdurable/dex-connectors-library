# OneSpan Sign package and signer Flows (Python)

The Worker registers package inspection from `flow.py` and all remaining package and signer Flows from `operations.py`. Package inspection calls `getPackage` through the static `onespan-sign` connection and persists the selected package status. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/onespan/sign/python`, run `uv run python -m examples.package_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `OneSpanSignPackageInspectionPython` with a unique Flow ID and input `{"packageId":"9sKhW-h-qS9m6Ho3zRv3n2a-rkI="}`. Replace the sample ID with one returned by OneSpan Sign.

Generate and lint an operation’s FDG 2.0 graph from the Python package directory.

```sh
dexcli visualize examples/package_inspection/operations.py --flow OneSpanSignSendPackagePython --schema-version 2.0 --lint app --json --python .venv/bin/python --out /tmp/onespan-python-fdg --open=false
```

With `dexcli dev -open=false` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/package_inspection`. The tests exercise all twelve operations through a real Dex Worker and Client with local provider fixtures. They verify delivery succeeds after a 503 refusal and stops at the configured send cap when every outcome is ambiguous. Live OneSpan authorization and API calls have not been verified.
