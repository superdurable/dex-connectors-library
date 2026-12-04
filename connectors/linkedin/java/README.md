# LinkedIn for Dex Java

The [Worker](examples/io/superdurable/dexconnectors/linkedin/LinkedInWorker.java) runs two examples. Configure the LinkedIn OpenID Connect application and consent in Dex Web using the [connector guide](../README.md). Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex server and supply the project configuration to the Worker.

| Worker command | Dex connection | Behavior |
| --- | --- | --- |
| `./gradlew linkedInWorker` | `linkedin-profile` | Start `JavaLinkedInGetAuthenticatedProfile` with `{}` to return the connected member's bounded identity claims and verified email. |
| `./gradlew linkedInWorker --args=profileChanged` | `linkedin-profile-watcher` | Register the `own-profile-changes` binding to start `JavaLinkedInProfileChange` when the connected member's profile changes. |

The [profile change Flow](examples/io/superdurable/dexconnectors/linkedin/ProfileChangedFlow.java) receives the previous and current profile plus an ordered list of changed fields. Its first poll establishes a baseline without starting a Flow. Renewing a picture URL signature updates the cursor silently. Changing the member on the connection establishes a new baseline. The project runner stores the cursor and pending deliveries in project storage. The default poll interval is 15 minutes and the minimum is one minute.

The [profile query Flow](examples/io/superdurable/dexconnectors/linkedin/GetAuthenticatedProfileFlow.java) uses the connection's current access token. A refresh-capable connection can renew a rejected token and retry once. LinkedIn must grant programmatic refresh for token renewal to succeed.

Run the Go-recorded query, profile and Trigger fixtures, OAuth refresh tests, and both local Worker tests from this directory.

```sh
./gradlew check dexDevTest build
dexcli visualize examples/io/superdurable/dexconnectors/linkedin/GetAuthenticatedProfileFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/linkedin-java-profile
dexcli visualize examples/io/superdurable/dexconnectors/linkedin/ProfileChangedFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/linkedin-java-change
```
