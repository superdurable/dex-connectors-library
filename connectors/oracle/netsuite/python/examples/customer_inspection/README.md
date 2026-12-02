# Oracle NetSuite customer and vendor Flows (Python)

The Worker registers customer inspection from `flow.py` and the remaining customer and vendor operations from `operations.py`. Configure the static `oracle-netsuite` connection as described in the [connector guide](../../../README.md). Run `uv run python -m examples.customer_inspection.worker` from the Python package directory and start the desired Flow with its operation input.

Generate and lint a Flow’s FDG 2.0 graph from the Python package directory.

```sh
dexcli visualize examples/customer_inspection/operations.py --flow OracleNetSuiteCreateCustomerPython --schema-version 2.0 --lint app --json --python .venv/bin/python --out /tmp/oracle-netsuite-python-fdg --open=false
```

With `dexcli dev -open=false` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/customer_inspection`. These tests exercise all ten operations through a real Dex Worker and Client against local provider fixtures. The create tests return HTTP 500 on the first send and verify recovery by external ID. Live Oracle NetSuite OAuth and API calls have not been verified.
