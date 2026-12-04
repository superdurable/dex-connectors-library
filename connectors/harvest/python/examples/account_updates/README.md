# Update a Harvest resource

Start the Worker with `uv run python -m examples.account_updates.worker` from the package directory. It loads the configured `harvest` connection. Set the operation and the fields to change. Supply a resource ID for all operations except `updateCompany`. The successful Flow result contains the provider-confirmed record. Unspecified fields retain their values.

Generate the example graph with `dexcli visualize examples/account_updates/flow.py --python .venv/bin/python --language python --schema-version 2.0 --lint app --json --open=false --out /tmp/harvest-update-graph`.

The `stopTimeEntry` Step accepts a positive time entry ID and returns the confirmed entry on `stopped`. After an unconfirmed request, the next attempt reads the timer first. A stopped timer completes immediately. A running timer receives another stop request. A missing timer selects `notFound`.
