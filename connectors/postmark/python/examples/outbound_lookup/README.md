# Postmark Python Flows

Configure the static `postmark` connection with a server token using the [authorization guide](../../../README.md). From `connectors/postmark/python`, run `uv run python -m examples.outbound_lookup.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

The Worker registers the outbound lookup Flow and the [email, template, bounce, suppression, and inbound Flows](operations.py). Start `PostmarkListTemplatesPython` with a unique Flow ID and input `{"count":10,"offset":0}` to read a template page. Optional branches fail when selected.
