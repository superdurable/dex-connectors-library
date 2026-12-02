# SendGrid statistics Flow

This runnable Flow reads SendGrid global email statistics through the static `sendgrid` connection. It persists safe request and result fields, then completes on `found`. Optional failure branches are unwired and fail the Flow. The integration test runs this same Flow through a real Dex Worker and Client with a local provider stand-in.

## Start

In Dex Web Connections, select SendGrid and use the guide at https://app.sendgrid.com/settings/api_keys to create or select a read-enabled API key. Save it in the secret `api_key` field; leave the base URL and safety limits blank for their defaults. With the project environment configured and `dexcli dev` running, start the Worker with `npm run example:stats` and start a Flow with `npm run example:stats:start -- examples/stats/input.example.json`. Set `DEX_FLOW_SERVICE_ADDRESS` if Dex is not at its default local address.

## Strict FDG 2.0 generation

From the package root, run `dexcli visualize ./examples/stats/flow/workflow.ts --schema-version 2.0 --json --out ./build/stats`. The command must report `valid: true`; an unpublished connector may require a local release override.

The provider key, live authorization, and Dex Web form have not been verified against SendGrid.

Build the package and make its package import available for strict Flow analysis.

```sh
npm run build
npm install --prefix examples/stats --no-save --no-package-lock --ignore-scripts .
```

## Marketing and mail Flows

The same Worker registers the Flows below. Start each with the matching typed input and a unique Flow ID. Use a test sender, recipients, and list for any live checks. [Sample inputs and outputs](../../../../../conformance/connectors/sendgrid/scenarios.json)

| Flow | Input type |
| --- | --- |
| `SendGridGetContactTypeScript` | `ContactIDInput` |
| `SendGridSearchContactsTypeScript` | `SearchContactsInput` |
| `SendGridListContactsTypeScript` | `ListContactsInput` |
| `SendGridUpsertContactTypeScript` | `UpsertContactInput` |
| `SendGridDeleteContactTypeScript` | `ContactIDInput` |
| `SendGridGetListTypeScript` | `ListIDInput` |
| `SendGridListListsTypeScript` | `ListListsInput` |
| `SendGridUpdateListTypeScript` | `UpdateListInput` |
| `SendGridDeleteListTypeScript` | `ListIDInput` |
| `SendGridCreateListTypeScript` | `CreateListInput` |
| `SendGridSendMailTypeScript` | `SendMailInput` |

Generate a strict Flow graph from the package directory. Replace the Flow name to check another operation.

```sh
dexcli visualize examples/stats/operations.ts --flow SendGridCreateListTypeScript --schema-version 2.0 --lint app --json --out /tmp/sendgrid-list-fdg --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run `npm run test:integration` from the package directory. The test uses synthetic credentials and Go-recorded responses. It checks 503 recovery during list creation and mail acceptance and preserves exact list counts.
