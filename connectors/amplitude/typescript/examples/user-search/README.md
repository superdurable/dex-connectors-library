# Amplitude TypeScript examples

The Worker registers seven Flows using the static `amplitude` connection. Optional branches are unwired and fail the Flow if selected. Configure the project API key and secret key in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/amplitude/typescript`, run `npm run example:worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start one of the following Flow types in Dex Web with a unique Flow ID and input for your project.

| Flow type | Sample input |
| --- | --- |
| `AmplitudeUserSearchTypeScript` | `{"user":"example-user"}` |
| `AmplitudeQueryChartTypeScript` | `{"chartID":"abc123"}` |
| `AmplitudeGetActiveUserCountsTypeScript` | `{"startDate":"20261101","endDate":"20261102"}` |
| `AmplitudeGetUserActivityTypeScript` | `{"amplitudeID":"12345"}` |
| `AmplitudeTrackEventTypeScript` | `{"userID":"example-user","eventType":"purchase"}` |
| `AmplitudeIdentifyUserTypeScript` | `{"userID":"example-user","propertyName":"plan","propertyValue":"pro"}` |
| `AmplitudeUnsetUserPropertyTypeScript` | `{"userID":"example-user","propertyName":"oldPlan"}` |

The event Flow uploads to the configured project. The property Flows set or remove values for future events. Use IDs and properties from a test project when exercising those Flows.

To start the search Flow from a terminal, run `npm run example:start -- example-user`.
