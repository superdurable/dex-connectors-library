# SendGrid Python examples

The Worker registers the statistics demo and the resource Flows below. Configure the static `sendgrid` connection in Dex Web and run `uv run python -m examples.demo.worker` from the Python package directory. [Connection setup](../../../README.md)

## Marketing and mail Flows

The same Worker registers the Flows below. Start each with the matching typed input and a unique Flow ID. Use a test sender, recipients, and list for any live checks. [Sample inputs and outputs](../../../../../conformance/connectors/sendgrid/scenarios.json)

| Flow | Input type |
| --- | --- |
| `SendGridGetContactPython` | `ContactIDInput` |
| `SendGridSearchContactsPython` | `SearchContactsInput` |
| `SendGridListContactsPython` | `ListContactsInput` |
| `SendGridUpsertContactPython` | `UpsertContactInput` |
| `SendGridDeleteContactPython` | `ContactIDInput` |
| `SendGridGetListPython` | `ListIDInput` |
| `SendGridListListsPython` | `ListListsInput` |
| `SendGridUpdateListPython` | `UpdateListInput` |
| `SendGridDeleteListPython` | `ListIDInput` |
| `SendGridCreateListPython` | `CreateListInput` |
| `SendGridSendMailPython` | `SendMailInput` |

Generate a strict Flow graph from the package directory. Replace the Flow name to check another operation.

```sh
dexcli visualize examples/demo/operations.py --flow SendGridCreateListPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/sendgrid-list-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run `uv run pytest examples/demo/resource_integration_test.py` from the package directory. The test uses synthetic credentials and Go-recorded responses. It checks 503 recovery during list creation and mail acceptance and preserves exact list counts.
