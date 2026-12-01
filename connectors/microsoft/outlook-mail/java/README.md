# Microsoft Outlook Mail Connector for Java

`io.superdurable:dex-connector-microsoft-outlook-mail` provides typed Dex Steps for reading and organizing mail through Microsoft Graph. The operations support delegated Microsoft 365 OAuth and app-only access scoped to a configured mailbox.

| Dex Step factory | Runnable Flow | Behavior |
| --- | --- | --- |
| `OutlookMailSteps.newSearchMessagesStep` | [SearchMessagesFlow](examples/io/superdurable/dexconnectors/outlookmail/SearchMessagesFlow.java) | Lists one page of message summaries using OData filters and an optional continuation cursor. |
| `OutlookMailSteps.newGetMessageStep` | [GetMessageFlow](examples/io/superdurable/dexconnectors/outlookmail/GetMessageFlow.java) | Reads a message and its attachment metadata without changing its read state. |
| `OutlookMailSteps.newMoveMessageStep` | [MoveMessageFlow](examples/io/superdurable/dexconnectors/outlookmail/MoveMessageFlow.java) | Moves one message to an existing folder, skipping the write when the message is already there. |
| `OutlookMailSteps.newSetMessageFlagsStep` | [SetMessageFlagsFlow](examples/io/superdurable/dexconnectors/outlookmail/SetMessageFlagsFlow.java) | Sets the read state, follow-up flag, or categories. An empty category list clears the categories. |

Configure the `outlook-mail-support` connection in a hosted Dex project using one of the connector's authorization methods. For app-only setup, leave the optional `access_token` field blank so the Worker obtains the token from Entra. Start `./gradlew outlookMailWorker` from this directory with the project's `DEX_PROJECT_*` environment. `DEX_FLOW_SERVICE_ADDRESS` defaults to `127.0.0.1:8801`. The Worker registers one `JavaOutlookMail…` Flow per operation in the table. [Microsoft 365 connection setup](../README.md)

Run `./gradlew test` for the Go-recorded scenarios and manifest authorization agreement tests. Run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 ./gradlew dexDevTest` against a running Dex development server for the runnable Flows. The Flow tests use synthetic credentials and a local Graph responder. The move and flag tests verify that Dex retries read the current state after an unconfirmed write and finish when the requested state is already present. Live Microsoft 365 authorization, mailbox operations, and folder selection remain unverified.

Until Java Connector SDK 0.1.0 is published, append `--include-build ../../../../sdkjava` to the Gradle commands to use the SDK source in this checkout.
