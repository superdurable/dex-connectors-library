# Azure DevOps work item query Flow (Python)

Run a flat WIQL SELECT and return the matching work item IDs in provider order. Configure the static `azure-devops` connection as described in the [connector README](../../../README.md). Run these commands from the language package with a Dex project environment.

```sh
uv sync --locked
uv run python -m examples.work_item_query.worker
```

Start a local Dex service and set `DEX_FLOW_SERVICE_ADDRESS`. Run `uv run pytest examples/work_item_query/integration_test.py` to verify provider retry and the persisted result with synthetic credentials.

Generate and lint the graph with `dexcli visualize examples/work_item_query/flow.py --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/work_item_query-fdg`.
