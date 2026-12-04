# Microsoft Outlook Mail Connector for Rust

`dex-connector-microsoft-outlook-mail` provides typed Dex Steps for reading, organizing, and sending Microsoft Graph mail. The operations support delegated Microsoft 365 OAuth and app-only access scoped to a configured mailbox.

| Dex Step factory | Runnable Flow | Behavior |
| --- | --- | --- |
| `new_search_messages_step` | [search_messages](examples/search_messages.rs) | Lists one page of summaries in a folder with optional sender, subject, time, and unread filters. |
| `new_get_message_step` | [get_message](examples/get_message.rs) | Reads a message and, when present, its attachment metadata. |
| `new_send_message_step` | [send_message](examples/send_message.rs) | Sends a new plain-text email using a marked draft. |
| `new_reply_to_message_step` | [reply_to_message](examples/reply_to_message.rs) | Sends a threaded reply using an Outlook reply draft. |
| `new_move_message_step` | [move_message](examples/move_message.rs) | Moves a message to an existing folder when its current folder differs. |
| `new_set_message_flags_step` | [set_message_flags](examples/set_message_flags.rs) | Sets the read state, follow-up flag, or categories. An empty category list clears the categories. |

Create the `outlook-mail-support` connection with one of the connector's two authorization methods. Leave the optional `access_token` field blank for app-only setup so the Worker can obtain it from Entra. For a local connection, set `DEX_CONNECTOR_CONFIG_FILE` to the private Dex Web connection configuration file. A hosted Worker uses the project's `DEX_PROJECT_*` environment. Start `cargo run --example search_messages` or another example from the table. Set `DEX_FLOW_SERVICE_ADDRESS` when the Dex service differs from `127.0.0.1:8801`. [Microsoft 365 connection setup](../README.md)

Run `cargo test --locked --tests` for Go-recorded provider scenarios and manifest authorization agreement cases. With a Dex dev server running, run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --examples -- --ignored` to test the example Flows against a local Graph responder. The move and flag examples verify that a retry reads the mailbox state after an unconfirmed write and skips the write if the change is already present. Tests use synthetic credentials. Live Microsoft 365 authorization, mailbox operations, and folder selection remain unverified.

The send and reply Steps record a draft ID and dispatch count before sending. A retry reads the draft or its Sent Items copy before sending again. The `uncertain` branch identifies the draft and marker when an earlier send remains unconfirmed and the Step cannot send again.

Until Rust Connector SDK 0.1.0 is published, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'` to the Cargo commands to use the SDK source in this checkout.
