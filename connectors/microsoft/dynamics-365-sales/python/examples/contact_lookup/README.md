# Python Dynamics 365 Sales contact lookup Flow

The Worker runs `MicrosoftDynamics365SalesContactLookupPython` through the static `microsoft-dynamics-365-sales` connection and stores the contact in an Attribute. From this package, run `uv run python -m examples.contact_lookup.worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start a Flow with a unique ID and `FindContactInput(email_address="ada@example.com")`. Optional branches are unwired. `integration_test.py` runs the same Flow against real Dex with a local Entra and Dataverse fixture. Configure the connection with the [connector guide](../../../README.md).

The Worker also serves the five [account Flows](accounts.py). Listing takes a result count from 1 to 100. Creating takes an account name and derives a stable UUID from the Dex call. Reading and deleting take an account UUID, and updating takes a UUID and replacement name. The integration test starts each Flow against a local Dataverse stand-in and verifies confirmation after a create retry.

Generate the account creation graph with `dexcli visualize examples/contact_lookup/accounts.py --flow Dynamics365SalesCreateAccountPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out - --open=false`.
