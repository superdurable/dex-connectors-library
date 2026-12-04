# Front contact lookup Flow

This Flow uses the static `front-support` connection to find the Front contact
that owns one email handle. Run its Worker with `python -m
examples.contact_lookup.main` after configuring the connection through Dex Web.
The connection holds an API token; the Flow input is only an email address.

Start `dexcli dev` and configure `front / front-support` in Dex Web **Connections**.
Create the Front API token using the authorization guide in
[`connector.yaml`](../../../connector.yaml). In Front, an admin opens
<https://app.frontapp.com/> > **Settings > Developers > API Tokens**,
creates a token with contact read access, and copies its secret into Dex Web.
Leave the response byte limit blank for the displayed default. Set
`DEX_CONNECTOR_CONFIG_FILE` to the private `connections.json` exported by that
project, then run:

```sh
uv sync --locked
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 \
  DEX_CONNECTOR_CONFIG_FILE=/path/to/connections.json \
  uv run python -m examples.contact_lookup.main
```

The Worker registration uses the real application source in [`main.py`](main.py).
Start `FrontContactLookupPython` with `sample-input.json` using a Dex Client.
Only the `found` branch is wired; a missing contact, provider rejection,
invalid response, or local defect fails the Flow. `integration_test.py` runs
this Flow through a real Dex Worker and Client against a local Front stand-in.
Live Front authorization and provider behavior remain unverified.

## Directory, message history, and new-message Flows

The same Worker registers the Flows in [`operations.py`](operations.py). Start them by Flow type using a Dex Client with the corresponding operation input. The table uses JSON field names and sample IDs. Replace them with resources accessible to the `front-support` connection.

| Flow type | Example input |
| --- | --- |
| `FrontGetContactPython` | `{"contactId":"crd_100"}` |
| `FrontListContactsPython` | `{"pageSize":25}` |
| `FrontListInboxesPython` | `{}` |
| `FrontListTagsPython` | `{"pageSize":25}` |
| `FrontListTeammatesPython` | `{}` |
| `FrontGetMessagePython` | `{"messageId":"msg_100"}` |
| `FrontListConversationMessagesPython` | `{"conversationId":"cnv_100","pageSize":25}` |
| `FrontListConversationCommentsPython` | `{"conversationId":"cnv_100"}` |
| `FrontSendNewMessagePython` | `{"authorId":"tea_123","channelAddress":"support@example.com","subject":"Order","text":"Hello Jane","to":["jane@example.com"]}` |

Grant the token the matching contact, inbox, teammate, tag, or message read permission. For the send Flow, grant message send permission and take `channelAddress` from Front **Settings > Channels**. The sample uses example addresses. Replace them with your channel and intended recipients before sending. An accepted send returns `messageUid`.

From the package directory, generate the strict 2.0 graph for a new Flow by passing its Flow type.

```sh
dexcli visualize examples/contact_lookup/operations.py --flow FrontGetMessagePython --python .venv/bin/python \
  --schema-version 2.0 --lint app --json --out - --open=false
```
