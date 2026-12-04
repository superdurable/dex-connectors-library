# Amplitude Python examples

The Worker registers seven Flows using the static `amplitude` connection. Optional branches are unwired and fail the Flow if selected. Configure the project API key and secret key in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/amplitude/python`, run `uv run python -m examples.user_search.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start one of the following Flow types in Dex Web with a unique Flow ID and input for your project.

| Flow type | Sample input |
| --- | --- |
| `AmplitudeUserSearchPython` | `{"user":"example-user"}` |
| `AmplitudeQueryChartPython` | `{"chartID":"abc123"}` |
| `AmplitudeGetActiveUserCountsPython` | `{"startDate":"20261101","endDate":"20261102"}` |
| `AmplitudeGetUserActivityPython` | `{"amplitudeID":"12345"}` |
| `AmplitudeTrackEventPython` | `{"userID":"example-user","eventType":"purchase"}` |
| `AmplitudeIdentifyUserPython` | `{"userID":"example-user","propertyName":"plan","propertyValue":"pro"}` |
| `AmplitudeUnsetUserPropertyPython` | `{"userID":"example-user","propertyName":"oldPlan"}` |

The event Flow uploads to the configured project. The property Flows set or remove values for future events. Use IDs and properties from a test project when exercising those Flows.
