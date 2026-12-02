# SurveyMonkey Python connector

The 0.2.0 package implements all 13 SurveyMonkey operations. It replays requests, branch decisions, retries, and outputs against the Go reference. The response output excludes answers and respondent data. Create a private app in [SurveyMonkey Developer Portal](https://developer.surveymonkey.com), open My Apps > the app > Settings, and store its Access Token in the Dex connection secret. Use the API v3 base URL for the account region. See [the connector README](../README.md) and [the runnable example](examples/survey_inspection/README.md).

Custom connections using `new_connection_with_operations` must supply handlers for the 11 added operations. Survey and collector creation use a default cap of three possibly effective sends, then route an unconfirmed outcome to `uncertain`. Live SurveyMonkey authorization and provider behavior remain unverified.
