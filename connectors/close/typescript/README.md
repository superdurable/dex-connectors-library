# Close TypeScript connector

`@superdurable/connector-close` provides 18 Queries and 28 Mutations for Dex. It resolves the secret API key from the named connection
on each call. The key never enters a Flow input, receipt, or result.

## Install and connect

```sh
npm install @superdurable/connector-close @superdurable/connectors-sdk @superdurable/dex
```

Create a Dex Web `close` connection named `close`. From
[Close Settings > Developer > API Keys](https://app.close.com/settings/api/),
create a token for a user with the permissions needed for the selected operation and paste it into the secret `api_key` field.
Leave `baseUrl`, `timeout`, and `maxResponseBytes` blank for their manifest
defaults. See the [runnable lookup example](examples/close-lookup/README.md)
for Worker and starter files.

## Operations

`newListLeadsStep` reads a bounded page and `newGetLeadStep` reads a `lead_`
identifier. The example wires the happy-path `listed` and `found` branches.
An unwired optional branch fails the Flow. A 404 on `getLead` selects
`notFound`; definitive provider rejections select `providerRejected`;
malformed or oversized JSON selects `invalidResponse`; invalid local input or
credentials select `defect`. Rate limits, 408, 409, 5xx, and transport failures
retry under the Dex Step retry policy. Provider error bodies are never copied
into failures.

| Close resource | Read factories | Delete factory |
| --- | --- | --- |
| Lead | `newListLeadsStep`, `newGetLeadStep` | `newDeleteLeadStep` |
| Contact | `newListContactsStep`, `newGetContactStep` | `newDeleteContactStep` |
| Task | `newListTasksStep`, `newGetTaskStep` | `newDeleteTaskStep` |
| Note | `newListNotesStep`, `newGetNoteStep` | `newDeleteNoteStep` |
| Email | `newListEmailsStep`, `newGetEmailStep` | `newDeleteEmailStep` |
| SMS | `newListSMSStep`, `newGetSMSStep` | `newDeleteSMSStep` |
| Meeting | `newListMeetingsStep`, `newGetMeetingStep` | `newDeleteMeetingStep` |
| Opportunity | `newListOpportunitiesStep`, `newGetOpportunityStep` | `newDeleteOpportunityStep` |
| Call | `newListCallsStep`, `newGetCallStep` | `newDeleteCallStep` |

Lists of related records require a `leadId` and accept optional `skip` and `limit`. A zero or omitted limit requests 100 records. Task lists accept up to 1000 records per page and opportunity lists accept up to 250. A detail query takes the ID returned by the list. The [contact inspection Flow](examples/close-lookup/flow/contact-inspection.ts) runs both Steps and returns an empty result when the page has no records.

The [deletion Flow](examples/close-lookup/flow/resource-deletion.ts) requires an explicit resource and ID. Deleting a lead also removes its child records. A successful response or a first-attempt 404 with a definite Close refusal selects `deleted` and returns the resource ID. Conflicting responses, ambiguous bodies and refusals after an unconfirmed attempt retry under the Step policy. A definite first-attempt refusal selects `providerRejected` for other supported refusal statuses. The operation uses the Dex call ID to correlate attempts and sends no idempotency header to Close.

The connection factories infer the operations provided by the client or mock. Existing code typed as `Connection` retains its two lead Queries. For explicit typing, the [deletion Flow](examples/close-lookup/flow/resource-deletion.ts) uses `Connection<Operations>`, and each inspection Flow names the two Queries it needs.

## Calls and opportunities

The [sales activity Flow](examples/close-lookup/flow/sales-activity.ts) lists, reads, logs, and updates calls, and lists, reads, creates, and updates opportunities. A logged call selects `logged`. A created opportunity selects `created`. Both use the connector's bounded send and read-back policy.

Opportunity amounts are integer cents. The SDK models preserve a missing provider amount as `null` and preserve zero as a value. Use ordinary numbers through JavaScript's safe integer range. For larger integers, use `parseExactIntegerJSON` on the original JSON text. Pass `exactIntegerJSONCodec` to application Steps and to `singleOutput` when these values cross Dex boundaries. The [Worker integration test](test/integration/sales-activity.integration.test.ts) exercises exact values for amounts, call durations and pagination offsets.

## Verification

```sh
npm ci
npm run check
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:23740 npm run test:integration
```

The integration test needs a running `dexcli dev` at the address in
`DEX_FLOW_SERVICE_ADDRESS` and uses a local provider fixture on an assigned port.
The example Worker and starter also require `DEX_FLOW_SERVICE_ADDRESS`.
Recorded Go conformance scenarios verify
the provider request, response branches, retries, and exact SDK output.
Live Close authorization and provider responses have not been exercised.

## Update, create and send

The [record update Flow](examples/close-lookup/flow/resource-update.ts) uses the operation-specific update Steps for leads, contacts, tasks, notes, email drafts, SMS drafts and meetings. A PUT includes only the supplied fields. A valid empty string clears an optional text field, and an explicit `false` clears a flag. A confirmed replacement returns the updated record.

The [creation Flow](examples/close-lookup/flow/create-record.ts) creates leads, contacts, tasks, notes, email drafts and SMS drafts. The [draft submission Flow](examples/close-lookup/flow/send-draft.ts) submits an existing email or SMS draft by ID. When writing an application with `createEmail` or `createSMS`, `status: "outbox"` requests delivery.

Close does not deduplicate these writes. The Connector records each possible dispatch in the Dex checkpoint. The default cap is three possible sends per call. A proven connection failure before dispatch preserves the remaining budget. After a possible draft send, the Connector reads the activity first. An `outbox` or `sent` status confirms submission. For creation, a checkpointed provider ID enables a lookup before another POST. An unconfirmed outcome at the cap selects `uncertain`.
