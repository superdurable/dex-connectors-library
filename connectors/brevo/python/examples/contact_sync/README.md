# Brevo Python Flows

Configure the static `brevo` connection with the secret Brevo API key using the [connection guide](../../../README.md). From `connectors/brevo/python`, run `uv run python -m examples.contact_sync.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

The Worker registers the contact sync Flow and [Flows for contact, attribute, sender, and email operations](operations.py). Start `BrevoListContactsPython` with a unique Flow ID and input `{"limit":25,"offset":0}` to read a contact page. Optional branches fail when selected.
