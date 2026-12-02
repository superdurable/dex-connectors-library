# Pub/Sub Flows (Python)

The Worker registers the topic discovery Flow in `flow.py` and one Flow for each remaining operation in `operations.py`. Configure the static `google-pubsub` Dex Web connection using the [connector guide](../../../README.md). From the Python package directory, run `uv run python -m examples.topics.worker` and start the desired Flow with its operation input.

Generate a strict FDG 2.0 for any operation Flow from the package directory. For example, run `dexcli visualize examples/topics/operations.py --flow GooglePubSubPublishMessagePython --schema-version 2.0 --lint app --json --python .venv/bin/python --out /tmp/google-pubsub-python-fdg --open=false`.

With `dexcli dev -open=false` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/topics` to exercise all operations through a Dex Worker and Client against local provider fixtures. Live Google OAuth and API calls have not been verified.
