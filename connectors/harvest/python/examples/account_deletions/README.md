# Delete a Harvest resource

Start the Worker with `uv run python -m examples.account_deletions.worker` from the package directory. It loads the configured `harvest` connection. A Flow invocation requires an explicit operation and resource ID. Use the ID of a disposable resource in a test account when exercising the provider.

The supported operations are `deleteClient`, `deleteProject`, `deleteTimeEntry`, `deleteTimeEntryExternalReference`, `deleteUser`, `deleteContact`, `deleteTask`, `deleteInvoice`, `deleteExpense`, `deleteEstimate`. The successful result contains the deleted resource ID. A confirmed 404 on the first attempt selects `notFound`. A confirmed 404 on a later attempt completes the deletion.

Generate the example graph with `dexcli visualize examples/account_deletions/flow.py --python .venv/bin/python --language python --schema-version 2.0 --lint app --json --open=false --out /tmp/harvest-deletion-graph`.
