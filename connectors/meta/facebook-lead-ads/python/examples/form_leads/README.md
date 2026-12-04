# Facebook Lead Ads form leads Flow (Python)

Read one page of lead IDs, form IDs, ad IDs, and creation times. Configure the static `facebook-lead-ads` connection as described in the [connector README](../../../README.md). Run these commands from the language package with a Dex project environment.

```sh
uv sync --locked
uv run python -m examples.form_leads.worker
```

Start a local Dex service and set `DEX_FLOW_SERVICE_ADDRESS`. Run `uv run pytest examples/form_leads/integration_test.py` to verify provider retry and the persisted result with synthetic credentials.

Generate and lint the graph with `dexcli visualize examples/form_leads/flow.py --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/form_leads-fdg`.
