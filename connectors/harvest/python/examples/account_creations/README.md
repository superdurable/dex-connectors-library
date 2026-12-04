# Create a Harvest resource

Start the Worker with `uv run python -m examples.account_creations.worker` from the package directory. Configure the named `harvest` connection in Dex Web. Set `operation` to the Harvest operation name and fill in the fields it requires. Estimates and invoices accept a list of line items. The Flow returns the created record.

Generate the example graph with `dexcli visualize examples/account_creations/flow.py --python .venv/bin/python --language python --schema-version 2.0 --lint app --json --open=false --out /tmp/harvest-creation-graph`.
