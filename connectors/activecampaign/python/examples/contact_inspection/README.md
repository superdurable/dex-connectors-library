# ActiveCampaign Python contact inspection

This runnable Flow calls `listContacts` using the static `activecampaign` connection, stores the page in an Attribute, and completes with the typed result. Sign in at https://www.activecampaign.com/login, open Settings > Developer, copy the account API URL ending in `/api/3` into `baseUrl`, and save the user-specific API Key in the secret field. Blank `baseUrl` is invalid; blank timeout and response-size fields use their displayed defaults.

With `DEX_PROJECT_*` and `DEX_FLOW_SERVICE_ADDRESS` set for a running Dex development environment, run from `connectors/activecampaign/python`:

```bash
uv run python -m examples.contact_inspection.worker
```

Start Flow type `ActiveCampaignContactInspection` with a unique Flow ID and input `{"offset":0,"limit":20}`. The Worker has no inbound listener. Optional outcome branches are unwired and fail the Flow when selected.

## Inspect accounts, tags, lists, and deal notes

The same Worker serves the following Flows. Each lists a page, selects its first record, and looks up the ID in a separate Step. An empty page completes with a null record. A retry on the detail lookup reuses the selected ID.

| Flow | Source | Input |
| --- | --- | --- |
| `ActiveCampaignAccountInspectionPython` | [Account inspection](account_inspection.py) | Optional `offset` and `limit` |
| `ActiveCampaignTagInspectionPython` | [Tag inspection](tag_inspection.py) | Optional `offset` and `limit` |
| `ActiveCampaignListInspectionPython` | [List inspection](list_inspection.py) | Optional `offset` and `limit` |
| `ActiveCampaignDealNoteInspectionPython` | [DealNote inspection](deal_note_inspection.py) | Numeric `dealId`, optional `offset` and `limit` |

Use the Worker command above and start the selected Flow in Dex Web. For the deal note Flow, supply the numeric ID of an existing ActiveCampaign deal. The query accepts a zero-based offset and a page limit of 1–100. A zero or omitted limit selects 20.

From the Python package directory, run `uv run pytest examples/contact_inspection/integration_test.py` with `DEX_FLOW_SERVICE_ADDRESS` set to a running Dex service. Generate an FDG 2.0 graph with the package interpreter.

```sh
uv run dexcli visualize examples/contact_inspection/account_inspection.py --language python --schema-version 2.0 --lint app --json --out /tmp/activecampaign-account-python --open=false
```

## Inspect relationships and commerce connections

| Flow | Input and result |
| --- | --- |
| `ActiveCampaignAccountContactInspectionPython` · [AccountContactInspection](account_contact_inspection.py) | Supply optional numeric `accountId` and `contactId` filters, plus `offset` and `limit`. Returns the first association’s ID, account, contact and job title, or a null record for an empty page. |
| `ActiveCampaignCommerceConnectionInspectionPython` · [CommerceConnectionInspection](commerce_connection_inspection.py) | Supply optional `service` and `externalId` filters of up to 250 UTF-8 bytes. Omitted or zero `offset` and `limit` use provider defaults. Returns the first matching integration’s metadata or a null record. |
| `ActiveCampaignContactAudiencePython` · [ContactAudience](contact_audience.py) | Supply a numeric `contactId` and optional membership `offset` and `limit`. The Flow saves the membership page and retrieves all applied tag IDs, including when the selected membership page is empty. |
