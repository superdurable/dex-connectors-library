# SurveyMonkey Python survey inspection

This runnable Flow calls `listSurveys` using the static `surveymonkey` connection, stores the page in an Attribute, and completes with the typed result. Create a private app at https://developer.surveymonkey.com, open My Apps > the app > Settings, and configure its Access Token as a secret in Dex Web Connections. Set the API v3 base URL for EU or Canadian accounts; blank uses the displayed US default.

With `DEX_PROJECT_*` and `DEX_FLOW_SERVICE_ADDRESS` set for a running Dex development environment, run from `connectors/surveymonkey/python`:

```bash
uv run python -m examples.survey_inspection.worker
```

Start Flow type `SurveyMonkeySurveyInspection` with a unique Flow ID and input `{"page":1,"perPage":50}`. The Worker has no inbound listener. Optional outcome branches are unwired and fail the Flow when selected.

## Resource Flows

The same Worker registers the Flows below. Start each with its typed input and a unique Flow ID. The delete Flows act on the supplied IDs. Use disposable test resources when running them with a live connection. [Sample inputs and outputs](../../../../../conformance/connectors/surveymonkey/scenarios.json)

| Flow | Input type |
| --- | --- |
| `SurveyMonkeyGetSurveyPython` | `GetSurveyInput` |
| `SurveyMonkeyCreateSurveyPython` | `CreateSurveyInput` |
| `SurveyMonkeyUpdateSurveyPython` | `UpdateSurveyInput` |
| `SurveyMonkeyDeleteSurveyPython` | `DeleteSurveyInput` |
| `SurveyMonkeyListCollectorsPython` | `ListCollectorsInput` |
| `SurveyMonkeyGetCollectorPython` | `GetCollectorInput` |
| `SurveyMonkeyCreateCollectorPython` | `CreateCollectorInput` |
| `SurveyMonkeyUpdateCollectorPython` | `UpdateCollectorInput` |
| `SurveyMonkeyDeleteCollectorPython` | `DeleteCollectorInput` |
| `SurveyMonkeyListResponsesPython` | `ListResponsesInput` |
| `SurveyMonkeyDeleteResponsePython` | `DeleteResponseInput` |

Generate a strict graph from the package directory. Replace the Flow name to check another operation.

```sh
dexcli visualize examples/survey_inspection/operations.py --flow SurveyMonkeyCreateSurveyPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/surveymonkey-create-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/survey_inspection/resource_integration_test.py` from the package directory. The local integration uses synthetic credentials and Go-recorded provider responses, including a retry after HTTP 503 for both create Flows.
