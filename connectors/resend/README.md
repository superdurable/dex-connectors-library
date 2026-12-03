# Resend connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/resend/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/resend`.

This Dex connector calls the public Resend JSON API. Its
manifest version is `v0.3.0`; the Go module requires connector SDK `v0.38.0`
    and Dex Go SDK `v1.26.0` or newer. The runnable
[`welcome-email` example](go/examples/welcome-email/README.md) shows a
complete Worker and the generated operation-specific Step factory.
The [`manage-contact` example](go/examples/manage-contact/README.md) exercises
an absolute contact update through a real Dex Worker in its mock test.

The Python package is [`dex-connector-resend`](python/README.md), imported as
`dex_connectors.resend`.

The TypeScript package is [`@superdurable/connector-resend`](typescript/README.md).
Its [welcome email example](typescript/examples/welcome-email/README.md) registers
the generated `newSendEmailStep` with the static `resend` connection name and
verifies the Flow through a real Dex Worker and Client. Provider HTTP behavior
is replayed against Go-recorded scenarios; live Resend authorization remains
unverified.

For limited Go creates without a provider idempotency key, read-back can detect
absence or a conflict. Matching user-supplied fields cannot prove which call
created a resource, so an ambiguous matching result selects `uncertain`.

## Resource queries by language

Python, TypeScript, Java and Rust implement all 58 Go queries and 71 mutations on the static `resend` connection, including `sendEmail` and `sendBatchEmails`.

| Resource | Queries |
| --- | --- |
| Sent and received email | `getEmail`, `listEmails`, `getReceivedEmail`, `listReceivedEmails` |
| Email attachments | `getEmailAttachment`, `listEmailAttachments`, `getReceivedEmailAttachment`, `listReceivedEmailAttachments` |
| Contacts and segments | `getContact`, `listContacts`, `getSegment`, `listSegments`, `listContactSegments`, `listSegmentContacts` |
| Contact imports and suppressions | `getContactImport`, `listContactImports`, `getSuppression`, `listSuppressions` |
| Sending domains | `getDomain`, `listDomains`, `getDomainClaim` |
| Contact properties | `getContactProperty`, `listContactProperties` |
| Event types | `getEvent`, `listEvents` |
| Subscription topics | `getTopic`, `listTopics`, `getContactTopics` |
| Broadcasts | `getBroadcast`, `listBroadcasts`, `listBroadcastClickedLinks`, `listBroadcastRecipients` |
| Templates | `getTemplate`, `listTemplates` |
| Webhooks and deliveries | `getWebhook`, `listWebhooks`, `getWebhookEvent`, `listWebhookEvents`, `listWebhookEventAttempts` |
| Inboxes | `getInbox`, `listInboxes`, `getInboxThread`, `listInboxLabels`, `getInboxAgent` |
| Inbox threads and drafts | `listInboxThreads`, `searchInboxThreads`, `listInboxThreadEmails`, `getInboxThreadEmail`, `listInboxDrafts`, `getInboxDraft` |
| Automations | `getAutomation`, `listAutomations`, `getAutomationRun`, `listAutomationRuns` |
| Usage and email metrics | `getUsage`, `getEmailMetrics` |
| API request logs | `getLog`, `listLogs` |

Usage queries return both daily and monthly counters by default. Selecting a single period zeros the other counters. Email metrics preserve provider-defined keys in totals and dimensional rows.

Event lookups preserve the spelling and case of payload keys in `schema`. Contact property lookups return the provider’s `fallback_value`. Numeric defaults follow the Go connector’s binary64 precision.

All five languages expose deletion Steps for contacts, domains, topics, segments, contact properties, broadcasts, templates, suppressions, webhooks, events, automations, inboxes, inbox labels, inbox threads, and inbox drafts. Each sends a bodyless HTTP DELETE and returns the provider's acknowledgement on the `deleted` branch. An inbox thread acknowledgement can carry `deleted: false` when the thread was already moved. A named Resend refusal selects `notFound` for HTTP 404 or `providerRejected` for another definite rejection. An ambiguous response retries under the Step policy.

Each example accepts its typed operation input, including the parent resource identifiers for nested lookups. For example, the attachment Flow takes `emailId` and `attachmentId`, and `getContact` takes an ID or email in `idOrEmail`. Paged queries accept an optional `limit` and exclusive `after` cursor. A domain cursor requires a positive limit. Inbox labels return a single list. Automation and contact-import pages accept an optional `status`, automation runs also accept comma-separated statuses, and suppression pages accept an optional `origin`. The connection needs read access to the selected resource.

Seven resource actions use a bodyless POST. Removing a contact from a segment uses DELETE and requires a positive deletion acknowledgement. Each Step escapes the supplied resource ID as a single URL path segment. A successful stop requires the automation status `disabled`. Domain claim verification requires the claim ID and name. An incomplete acknowledgement retries within the Step policy.

| Operation | Successful branch |
| --- | --- |
| `stopAutomation` | `stopped` |
| `publishTemplate` | `published` |
| `cancelBroadcast` | `cancelled` |
| `verifyDomain` | `verificationStarted` |
| `cancelScheduledEmail` | `cancelled` |
| `verifyDomainClaim` | `verificationStarted` |
| `addContactToSegment` | `added` |
| `removeContactFromSegment` | `removed` |

The seventeen PATCH Steps select `updated` when Resend confirms the update. They send PATCH without a provider idempotency header. Optional fields are omitted when unset. Explicit false tracking settings and supported empty strings are sent to Resend.

| Operation | Fields sent |
| --- | --- |
| `updateContact` | Replaces first name, last name and unsubscribe status together. Empty names clear the stored values. |
| `updateDomain` | Sends selected tracking flags, tracking subdomain, TLS mode and sending or receiving capabilities. At least one capability must remain enabled when both are supplied. |
| `updateSegment` | Replaces the segment name. |
| `updateTopic` | Sends selected name, description and visibility. Name and description limits are measured in UTF-8 bytes. |
| `updateInbox` | Sends the internal name, the sender name, or both. An empty sender name clears it. |
| `updateInboxLabel` | Sends the label name, its six-digit hexadecimal color prefixed with `#`, or both. |
| `updateInboxThread` | Sends the read flag, folder, or both. Use `false` to mark the thread unread. Folders are `inbox`, `archive`, `spam`, and `trash`. |
| `updateInboxAgent` | Sends instructions, tone, or enabled actions. Use `clearInstructions` or `clearTone` to clear that setting. An empty action list disables all actions. |
| `updateBroadcast` | Updates selected draft fields. Name, segment, sender and subject must contain text when supplied. An empty reply-to list clears reply addresses. |
| `updateWebhook` | Changes the HTTPS endpoint, subscribed events, or delivery status. Supply at least one event when replacing subscriptions. Status accepts `enabled` and `disabled`. The result contains the webhook ID. |
| `updateInboxDraft` | Replaces the selected recipient lists, subject or body fields. An empty list clears that recipient list, and an empty string clears the corresponding content. |
| `updateEvent` | Replaces the event's field definitions with the supplied map, including an empty map. Set `clearSchema` with a null schema to remove the definition. Field types are `string`, `number`, `boolean`, and `date`. |
| `updateScheduledEmail` | Replaces a scheduled email's send time. Supply an RFC 3339 timestamp with an offset or `Z`. The Step preserves the supplied offset and fractional seconds. |
| `updateContactProperty` | Replaces a property's fallback value with a string or a finite JSON number. An empty string and numeric zero are valid. JSON numbers follow Go's binary64 decoding. |
| `updateContactTopics` | Sends each topic ID with its `opt_in` or `opt_out` choice in input order. Omitted, null and empty lists all send an empty topics array. The Flow returns the contact ID and subscriptions reported by Resend. |
| `updateTemplate` | Changes selected template fields. An empty reply-to or variable list clears it. A variable may omit its fallback or supply any JSON value, including null. |
| `updateAutomation` | Changes the name, status or graph. Supply steps and connections together when replacing the graph. Include a trigger among the 1–150 uniquely keyed steps and reference those keys in connections. |

`addInboxThreadLabels` posts 1–10 label IDs. `setInboxThreadLabels` replaces the label set with a PUT of up to 100 IDs. An explicit empty list sends `[]` to clear all labels. An omitted or null list sends `null`. `removeInboxThreadLabel` deletes one label by ID. All three return the labels reported by Resend. [Python example](python/examples/resource_queries/set_inbox_thread_labels.py) · [TypeScript example](typescript/examples/resource-queries/set-inbox-thread-labels.ts) · [Java example](java/examples/io/superdurable/dexconnectors/resend/SetInboxThreadLabelsFlow.java) · [Rust example](rust/examples/set_inbox_thread_labels.rs)

The draft update examples show how to bind the operation to a Worker. [Python](python/examples/resource_queries/update_inbox_draft.py) · [TypeScript](typescript/examples/resource-queries/update-inbox-draft.ts) · [Java](java/examples/io/superdurable/dexconnectors/resend/UpdateInboxDraftFlow.java) · [Rust](rust/examples/update_inbox_draft.rs)

The domain update examples use the static `resend` connection. [Python](python/examples/resource_queries/update_domain.py) · [TypeScript](typescript/examples/resource-queries/update-domain.ts) · [Java](java/examples/io/superdurable/dexconnectors/resend/UpdateDomainFlow.java) · [Rust](rust/examples/update_domain.rs)

`batchRemoveSuppressions` takes 1–100 suppression IDs or email addresses. The Step selects `removed` after every returned row confirms deletion. The Worker examples show how to bind each mutation.

| Operation | Python | TypeScript | Java | Rust |
| --- | --- | --- | --- | --- |
| `updateTemplate` | [Flow](python/examples/resource_queries/update_template.py) | [Flow](typescript/examples/resource-queries/update-template.ts) | [Flow](java/examples/io/superdurable/dexconnectors/resend/UpdateTemplateFlow.java) | [Flow](rust/examples/update_template.rs) |
| `updateAutomation` | [Flow](python/examples/resource_queries/update_automation.py) | [Flow](typescript/examples/resource-queries/update-automation.ts) | [Flow](java/examples/io/superdurable/dexconnectors/resend/UpdateAutomationFlow.java) | [Flow](rust/examples/update_automation.rs) |
| `batchRemoveSuppressions` | [Flow](python/examples/resource_queries/batch_remove_suppressions.py) | [Flow](typescript/examples/resource-queries/batch-remove-suppressions.ts) | [Flow](java/examples/io/superdurable/dexconnectors/resend/BatchRemoveSuppressionsFlow.java) | [Flow](rust/examples/batch_remove_suppressions.rs) |

The inbox message mutations reuse the Dex call ID as the Resend `Idempotency-Key` on every attempt. For a draft without recipients, supply a subject or message body. A reply needs text or HTML, and a forward needs at least one nonblank recipient. Sending a saved draft takes its inbox and draft identifiers.

| Operation | Python Flow | TypeScript Flow | Java Flow | Rust Flow |
| --- | --- | --- | --- | --- |
| `replyInboxThreadEmail` | [Python](python/examples/resource_queries/reply_inbox_thread_email.py) | [TypeScript](typescript/examples/resource-queries/reply-inbox-thread-email.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/ReplyInboxThreadEmailFlow.java) | [Rust](rust/examples/reply_inbox_thread_email.rs) |
| `forwardInboxThreadEmail` | [Python](python/examples/resource_queries/forward_inbox_thread_email.py) | [TypeScript](typescript/examples/resource-queries/forward-inbox-thread-email.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/ForwardInboxThreadEmailFlow.java) | [Rust](rust/examples/forward_inbox_thread_email.rs) |
| `createInboxDraft` | [Python](python/examples/resource_queries/create_inbox_draft.py) | [TypeScript](typescript/examples/resource-queries/create-inbox-draft.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateInboxDraftFlow.java) | [Rust](rust/examples/create_inbox_draft.rs) |
| `sendInboxDraft` | [Python](python/examples/resource_queries/send_inbox_draft.py) | [TypeScript](typescript/examples/resource-queries/send-inbox-draft.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/SendInboxDraftFlow.java) | [Rust](rust/examples/send_inbox_draft.rs) |

All five languages support the following operations with bounded retries. Their Step factories use the manifest’s send limit. Resend has no request-specific lookup for these writes, so an unconfirmed final send selects the `uncertain` branch.

| Operation | Python Flow | TypeScript Flow | Java Flow | Rust Flow |
| --- | --- | --- | --- | --- |
| `duplicateAutomation` | [Python](python/examples/resource_queries/duplicate_automation.py) | [TypeScript](typescript/examples/resource-queries/duplicate-automation.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/DuplicateAutomationFlow.java) | [Rust](rust/examples/duplicate_automation.rs) |
| `duplicateBroadcast` | [Python](python/examples/resource_queries/duplicate_broadcast.py) | [TypeScript](typescript/examples/resource-queries/duplicate-broadcast.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/DuplicateBroadcastFlow.java) | [Rust](rust/examples/duplicate_broadcast.rs) |
| `duplicateTemplate` | [Python](python/examples/resource_queries/duplicate_template.py) | [TypeScript](typescript/examples/resource-queries/duplicate-template.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/DuplicateTemplateFlow.java) | [Rust](rust/examples/duplicate_template.rs) |
| `replayWebhookEvent` | [Python](python/examples/resource_queries/replay_webhook_event.py) | [TypeScript](typescript/examples/resource-queries/replay-webhook-event.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/ReplayWebhookEventFlow.java) | [Rust](rust/examples/replay_webhook_event.rs) |
| `sendEvent` | [Python](python/examples/resource_queries/send_event.py) | [TypeScript](typescript/examples/resource-queries/send-event.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/SendEventFlow.java) | [Rust](rust/examples/send_event.rs) |

The five operations below look up the affected resource after an ambiguous write, before resending. A temporary lookup failure retries the read without sending another write. Even a matching resource can predate the request. Once the send limit is reached, a completed lookup leaves the outcome `uncertain`. All packages use the Go provider’s Unicode simple-fold classes for email comparison. Regenerate the shared table from `go/` with `go run ./internal/writecasefold > ../unicode-simple-fold.json`, then refresh the Python package copy from the repository root with `go run ./cmd/connectorctl generate --lang python connectors/resend/connector.yaml`. Batch suppression checks email addresses in input order and stops at the first missing or conflicting record. An unscheduled broadcast sends an empty POST body. Its historical `invalidResponse` branch remains available for existing Flow definitions. A malformed acknowledgement follows the same recovery path as a lost reply.

| Operation | Python Flow | TypeScript Flow | Java Flow | Rust Flow |
| --- | --- | --- | --- | --- |
| `createContact` | [Python](python/examples/resource_queries/create_contact.py) | [TypeScript](typescript/examples/resource-queries/create-contact.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateContactFlow.java) | [Rust](rust/examples/create_contact.rs) |
| `createInbox` | [Python](python/examples/resource_queries/create_inbox.py) | [TypeScript](typescript/examples/resource-queries/create-inbox.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateInboxFlow.java) | [Rust](rust/examples/create_inbox.rs) |
| `createSuppression` | [Python](python/examples/resource_queries/create_suppression.py) | [TypeScript](typescript/examples/resource-queries/create-suppression.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateSuppressionFlow.java) | [Rust](rust/examples/create_suppression.rs) |
| `batchAddSuppressions` | [Python](python/examples/resource_queries/batch_add_suppressions.py) | [TypeScript](typescript/examples/resource-queries/batch-add-suppressions.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/BatchAddSuppressionsFlow.java) | [Rust](rust/examples/batch_add_suppressions.rs) |
| `sendBroadcast` | [Python](python/examples/resource_queries/send_broadcast.py) | [TypeScript](typescript/examples/resource-queries/send-broadcast.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/SendBroadcastFlow.java) | [Rust](rust/examples/send_broadcast.rs) |

The following creation operations inspect Resend collections after an ambiguous write. Segment, topic and contact-property lookups follow at most 100 pages and restart at the first page after a lookup failure. Domain and domain-claim creation inspect the domain list. A matching domain name leads to a claim lookup for that domain ID. An incomplete list without a matching domain defers another write. Inbox label creation reads the labels for the specified inbox. A matching name can predate the request, so an unconfirmed write at the send limit selects `uncertain`.

| Operation | Python Flow | TypeScript Flow | Java Flow | Rust Flow |
| --- | --- | --- | --- | --- |
| `createDomain` | [Python](python/examples/resource_queries/create_domain.py) | [TypeScript](typescript/examples/resource-queries/create-domain.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateDomainFlow.java) | [Rust](rust/examples/create_domain.rs) |
| `createDomainClaim` | [Python](python/examples/resource_queries/create_domain_claim.py) | [TypeScript](typescript/examples/resource-queries/create-domain-claim.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateDomainClaimFlow.java) | [Rust](rust/examples/create_domain_claim.rs) |
| `createInboxLabel` | [Python](python/examples/resource_queries/create_inbox_label.py) | [TypeScript](typescript/examples/resource-queries/create-inbox-label.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateInboxLabelFlow.java) | [Rust](rust/examples/create_inbox_label.rs) |
| `createSegment` | [Python](python/examples/resource_queries/create_segment.py) | [TypeScript](typescript/examples/resource-queries/create-segment.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateSegmentFlow.java) | [Rust](rust/examples/create_segment.rs) |
| `createTopic` | [Python](python/examples/resource_queries/create_topic.py) | [TypeScript](typescript/examples/resource-queries/create-topic.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateTopicFlow.java) | [Rust](rust/examples/create_topic.rs) |
| `createContactProperty` | [Python](python/examples/resource_queries/create_contact_property.py) | [TypeScript](typescript/examples/resource-queries/create-contact-property.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateContactPropertyFlow.java) | [Rust](rust/examples/create_contact_property.rs) |

Webhook creation checks the HTTPS endpoint and ordered event list across subscription pages after an ambiguous write. Its output contains only the webhook ID. See the [Python](python/examples/resource_queries/create_webhook.py), [TypeScript](typescript/examples/resource-queries/create-webhook.ts), [Java](java/examples/io/superdurable/dexconnectors/resend/CreateWebhookFlow.java), and [Rust](rust/examples/create_webhook.rs) Flows.

Event creation accepts an optional flat schema. Omit it to leave the schema unspecified, or supply an empty map to send an empty schema. Recovery checks the exact event name, field names, and types across pages. See the [Python](python/examples/resource_queries/create_event.py), [TypeScript](typescript/examples/resource-queries/create-event.ts), [Java](java/examples/io/superdurable/dexconnectors/resend/CreateEventFlow.java), and [Rust](rust/examples/create_event.rs) Flows.

Broadcast creation always makes a draft. After an ambiguous write it reads the first broadcast with the requested name. Template creation checks matching names and aliases against the stored content and variables. Automation creation checks the name, effective status, and ordered graph. Both follow collection pages to detect duplicate matches. The examples below expose the same operations in each language.

| Operation | Python Flow | TypeScript Flow | Java Flow | Rust Flow |
| --- | --- | --- | --- | --- |
| `createBroadcast` | [Python](python/examples/resource_queries/create_broadcast.py) | [TypeScript](typescript/examples/resource-queries/create-broadcast.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateBroadcastFlow.java) | [Rust](rust/examples/create_broadcast.rs) |
| `createTemplate` | [Python](python/examples/resource_queries/create_template.py) | [TypeScript](typescript/examples/resource-queries/create-template.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateTemplateFlow.java) | [Rust](rust/examples/create_template.rs) |
| `createAutomation` | [Python](python/examples/resource_queries/create_automation.py) | [TypeScript](typescript/examples/resource-queries/create-automation.ts) | [Java](java/examples/io/superdurable/dexconnectors/resend/CreateAutomationFlow.java) | [Rust](rust/examples/create_automation.rs) |

The [Java Worker](java/examples/io/superdurable/dexconnectors/resend/ResendWorker.java) loads the `resend` connection from the Dex project. It also accepts an explicit `RESEND_API_KEY` environment override. Run `./gradlew resendWorker` in `java/` to serve all 129 Flows. Start `JavaResendGetContact` to look up one contact. Applications that load Dex project settings can bind the connection with `ResendClient.fromProject(project, "resend")`.

Each [Rust example](rust/examples) serves one Flow using the named Dex Web project connection. Run `cargo run --example get_contact` in `rust/` and start `RustResendGetContact`. Both languages read `DEX_FLOW_SERVICE_ADDRESS` for the Dex server address.

With a local Dex service running, use `./gradlew test dexDevTest` in `java/` and `cargo test --all-targets` in `rust/`. Tests replay the Go-recorded HTTP exchanges and run every example through a provider retry and a completed Dex Flow. Generate all Flow Definition Graphs from the connector directory with these commands.

```sh
for flow in java/examples/io/superdurable/dexconnectors/resend/*Flow.java; do
  dexcli visualize "$flow" --language java --schema-version 2.0 --lint app --json --open=false --out "/tmp/resend-$(basename "$flow" .java)"
done
for flow in rust/examples/*.rs; do
  dexcli visualize "$flow" --language rust --schema-version 2.0 --lint app --json --open=false --out "/tmp/resend-$(basename "$flow" .rs)"
done
```

Dex CLI v1.48.0 leaves the SDK Query and Mutation Steps unresolved in these graphs and omits their outgoing transitions. Java also reports an unresolved start input and unreachable completion Step. The Worker tests verify the actual transitions. Live Resend account access still needs provider authorization.

## Operations

| Operation | Kind | Output |
| --- | --- | --- |
| `sendEmail` | mutation | SentEmail |
| `getEmail` | query | Email |
| `listEmails` | query | EmailPage |
| `getContact` | query | Contact |
| `listContacts` | query | ContactPage |
| `getDomain` | query | Domain |
| `listDomains` | query | DomainPage |
| `updateContact` | mutation | ContactReference |
| `deleteContact` | mutation | DeletedContact |
| `deleteDomain` | mutation | DeletedDomain |
| `updateScheduledEmail` | mutation | EmailReference |
| `cancelScheduledEmail` | mutation | EmailReference |
| `createContact` | mutation | ContactReference |
| `createDomain` | mutation | DomainReference |
| `updateDomain` | mutation | DomainReference |
| `verifyDomain` | mutation | DomainReference |
| `sendBatchEmails` | mutation | SentEmailPage |
| `createTopic` | mutation | TopicReference |
| `getTopic` | query | Topic |
| `listTopics` | query | TopicPage |
| `updateTopic` | mutation | TopicReference |
| `deleteTopic` | mutation | DeletedTopic |
| `listEmailAttachments` | query | EmailAttachmentPage |
| `getEmailAttachment` | query | EmailAttachment |
| `listReceivedEmails` | query | ReceivedEmailPage |
| `getReceivedEmail` | query | ReceivedEmail |
| `listReceivedEmailAttachments` | query | EmailAttachmentPage |
| `getReceivedEmailAttachment` | query | EmailAttachment |
| `getEmailMetrics` | query | EmailMetrics |
| `createSegment` | mutation | SegmentReference |
| `getSegment` | query | Segment |
| `listSegments` | query | SegmentPage |
| `updateSegment` | mutation | SegmentReference |
| `deleteSegment` | mutation | DeletedSegment |
| `listSegmentContacts` | query | ContactPage |
| `addContactToSegment` | mutation | ContactSegmentReference |
| `removeContactFromSegment` | mutation | RemovedContactSegment |
| `listContactSegments` | query | SegmentPage |
| `getContactTopics` | query | ContactTopicPage |
| `updateContactTopics` | mutation | UpdatedContactTopics |
| `listContactImports` | query | ContactImportPage |
| `getContactImport` | query | ContactImport |
| `createContactProperty` | mutation | ContactPropertyReference |
| `getContactProperty` | query | ContactProperty |
| `listContactProperties` | query | ContactPropertyPage |
| `updateContactProperty` | mutation | ContactPropertyReference |
| `deleteContactProperty` | mutation | DeletedContactProperty |
| `createBroadcast` | mutation | BroadcastReference |
| `getBroadcast` | query | Broadcast |
| `listBroadcasts` | query | BroadcastPage |
| `updateBroadcast` | mutation | BroadcastReference |
| `deleteBroadcast` | mutation | DeletedBroadcast |
| `sendBroadcast` | mutation | BroadcastReference |
| `cancelBroadcast` | mutation | BroadcastReference |
| `duplicateBroadcast` | mutation | BroadcastReference |
| `listBroadcastRecipients` | query | BroadcastRecipientPage |
| `listBroadcastClickedLinks` | query | BroadcastClickedLinkPage |

Topic CRUD follows [Resend's Topics API](https://resend.com/docs/api-reference/topics/create-topic).
`createTopic` is `limited` with three possible sends and read-back by topic
name plus settings; an unconfirmed cap selects optional `uncertain`.
`getTopic` and `listTopics` are safe queries. `updateTopic` sets only the
selected absolute fields, and `deleteTopic` is repeat-safe. Find topic IDs
under [Resend Topics](https://resend.com/topics); blank IDs are invalid.
`defaultSubscription` is immutable and must be `opt_in` or `opt_out`.
Names are at most 50 characters, descriptions at most 200, and visibility is
`public` or `private`; blank visibility on creation uses private. See the
checked-in [create-topic Flow](go/examples/create-topic/README.md) for a
mock-backed Dex Worker and Client run.

Segment CRUD follows [Resend's Segments API](https://resend.com/docs/api-reference/segments/create-segment).
`createSegment` uses the `limited` tier, checks names across paginated
read-back, and caps possible sends at three. `getSegment`, `listSegments`,
and `listSegmentContacts` are safe reads; `updateSegment` is an absolute
rename, and `deleteSegment` is repeat-safe. Find segment IDs under
[Resend Segments](https://resend.com/segments); blank names and IDs are
invalid. The [create-segment Flow](go/examples/create-segment/README.md)
demonstrates the generated factory.

Contact segment membership and topic subscription operations use the `safe`
repeat tier: a repeated add, remove, or absolute subscription assignment
converges on the requested state. Contact IDs or email addresses come from
[Resend Contacts](https://resend.com/contacts); segment and topic IDs come
from their respective dashboard pages. Blank IDs are invalid. Topic choices
are `opt_in` or `opt_out`; pass one entry per topic whose subscription
should change. See the
[add-contact-to-segment Flow](go/examples/add-contact-to-segment/README.md)
for the generated factory and a real Dex mock run.

`listContactImports` and `getContactImport` are safe queries for import
progress and row counts. The list accepts a 1–100 `limit`, exclusive `after`
cursor, and optional `queued`, `in_progress`, `completed`, or `failed`
status. Find import IDs under [Resend Contacts](https://resend.com/contacts).
Creating an import requires multipart CSV upload and is outside this JSON
connector's supported operation shape.

Contact property CRUD follows [Resend's Contact Properties API](https://resend.com/docs/api-reference/contact-properties/create-contact-property).
`createContactProperty` is `limited` with three possible sends and read-back
by the unique key, type, and fallback value. Reads, absolute fallback
replacement, and deletion are `safe`. Property keys allow only ASCII letters,
digits, and underscores, up to 50 characters; type is `string` or `number`.
An update supplies a new fallback value of the property's type. Find property
IDs under [Resend Contacts](https://resend.com/contacts). The
[create-contact-property Flow](go/examples/create-contact-property/README.md)
exercises the generated factory through real Dex with a provider mock.

Broadcast creation always makes a draft; delivery is a separate
`sendBroadcast` step. `createBroadcast` uses `limited` with three possible
sends and paginated read-back by draft name, segment, sender, subject, topic,
and message body. `duplicateBroadcast` also uses `limited`: Resend does not
expose a correlation field for copies, so an unknown copy cannot be confirmed
by read-back, and the cap selects optional `uncertain`. Reads, absolute draft
updates, draft deletion, and cancellation use `safe`. `sendBroadcast` uses
`limited` with three possible sends because the send endpoint has no documented
idempotency key. It reads the broadcast before resending but cannot attribute
its status to this request; an unconfirmed send selects optional `uncertain` at
the cap.
Scheduled send input is RFC 3339; blank sends immediately. A canceled scheduled
broadcast returns to draft, while a canceled queued broadcast stops remaining
recipients. Recipient pages require an event `type`; `bounceType` applies
only to bounced events. Find IDs under
[Resend Broadcasts](https://resend.com/broadcasts) and see the
[create-broadcast Flow](go/examples/create-broadcast/README.md) for the
generated factory. Broadcast read results omit message bodies from durable
Flow state.

Sent and received attachment queries return metadata but omit Resend's
short-lived signed `download_url`, because that URL grants access to content.
Received-email queries return identifying metadata and attachment summaries;
message bodies and headers are omitted from durable Flow Results. Attachment
pages accept a 1–100 `limit` and an exclusive `after` cursor. Find email
IDs under [Resend Emails](https://resend.com/emails); blank IDs are invalid.
`getEmailMetrics` accepts ISO 8601 dates, an IANA timezone, hourly/daily/
weekly/monthly granularity, named measures and dimensions, and up to 100 IDs
per domain/email/broadcast filter. Email and broadcast filters are mutually
exclusive. Blank filters use the provider's defaults. The checked-in
[email-metrics Flow](go/examples/email-metrics/README.md) exercises the
generated query factory through real Dex with a provider mock.

The five new Go queries use the `safe` repeat tier and bounded HTTP responses.
List inputs accept a 1–100 item `limit`; zero uses Resend's default for emails
and contacts, or retrieves all domains. `after` is an exclusive ID cursor;
domain pages require `limit` when using it. Java and Rust also implement
these five queries, as do Python and TypeScript.

The five new Go writes use `safe` repeat semantics: contact fields and delivery
time are absolute replacements; deletion and cancellation converge on one
terminal state. Resend's contact, domain, and scheduled-email API pages define
their IDs and request formats. Supply a contact ID or email from **Contacts**,
a domain ID from **Domains**, or a scheduled email ID from **Emails**; blank IDs
are invalid. `scheduledAt` is an RFC 3339 timestamp with a timezone. These
fields are Flow inputs and never appear in Dex Web connection setup.

`createContact` and `createDomain` use the `limited` repeat tier and a maximum
of three possibly effective sends. Resend documents an idempotency key for
email sending and batch sending, but not these create endpoints. The connector
reads back by unique email or domain name after an unknown outcome, then
resends only while the Dex Fence permits. A reached cap with no confirmation
selects optional `uncertain`. Enter a contact email from **Contacts** or a DNS
domain name in **Domains**; blank or invalid identities are rejected locally.

`updateDomain` sets selected absolute tracking, TLS, and sending/receiving
capability fields with the `safe` tier. Omitted pointers preserve current
settings, while `false` disables tracking. `tls` is `opportunistic` or
`enforced`; capabilities are `enabled` or `disabled`, and at least one must
remain enabled. `verifyDomain` starts Resend's asynchronous DNS verification
cycle; repeating it is harmless and uses the `safe` tier. Its successful
branch confirms only that verification started, not that DNS is verified.
Find the domain ID under [Resend Domains](https://resend.com/domains), then
consult [update](https://resend.com/docs/api-reference/domains/update-domain)
and [verify](https://resend.com/docs/api-reference/domains/verify-domain)
for settings and DNS setup. The [`verify-domain` Flow](go/examples/verify-domain/README.md)
exercises the generated factory through real Dex with a provider mock. Domain
claim is dashboard-only; Resend has not published a claim API.

`sendEmail` sends the stable Dex call idempotency key in `Idempotency-Key`. Resend documents 24-hour key retention; the connector's default one-hour retry budget stays within that window. Keep any per-Step retry override shorter than 24 hours. The manifest therefore declares `sendEmail` `repeatOnUnknown: safe`. Every 409 retries with the same key, including `invalid_idempotent_request`, because the conflict cannot prove that no email was sent; only HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 with a complete provider error body selects `providerRejected`, and any other status or a malformed or oversized answer retries.

`sendBatchEmails` sends 1–100 complete email messages in one POST with the same
provider idempotency protection as `sendEmail`. Each message needs a verified
`from` address, 1–50 `to` recipients, subject, and HTML. The result contains
the provider ID of every queued email in input order. The operation uses the
`safe` tier because Resend deduplicates by `Idempotency-Key` for 24 hours; keep
retry overrides shorter than that retention period. See
[Resend batch sending](https://resend.com/docs/api-reference/emails/send-batch-emails)
and the runnable [`send-batch-emails` Flow](go/examples/send-batch-emails/README.md).

The batch operation checks the acknowledgement count before selecting the sent branch and preserves the provider’s ID order. After a timeout or an ambiguous acknowledgement, Dex retries with the same provider key. A structured refusal such as an HTTP 422 with a Resend error name selects `providerRejected`. The runnable examples use the static `resend` connection. [Go](go/examples/send-batch-emails/) · [Python](python/examples/resource_queries/send_batch_emails.py) · [TypeScript](typescript/examples/resource-queries/send-batch-emails.ts) · [Java](java/examples/io/superdurable/dexconnectors/resend/SendBatchEmailsFlow.java) · [Rust](rust/examples/send_batch_emails.rs)

## Authorization

Before sending, verify the sender domain in Resend under **Domains**; supply an address on that domain in the Flow input.

Start at [https://resend.com/api-keys](https://resend.com/api-keys) and follow
**API Keys > Create API Key**. Create a full-access API key to use contact and
domain reads and writes; a sending-only key still supports `sendEmail`. Copy its opaque
secret value; blank prevents requests. Paste the token in the
secret `api_key` field in Dex Web Connections.
The key travels only in `Authorization`. Leave `baseUrl`, `timeout`,
and `maxResponseBytes` blank for the displayed public endpoint and safety
defaults; override the base URL only for a compatible gateway or test server.

## Failures and retries

| Condition | Result |
| --- | --- |
| Successful documented response | operation's happy branch |
| Query HTTP 404, or Mutation HTTP 404 with a complete provider error body | `notFound` |
| Mutation HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 with a complete provider error body | `providerRejected` |
| Malformed or oversized successful JSON from `getEmail` | `invalidResponse` |
| Any safe Mutation's HTTP 409, unlisted status, empty or contradictory refusal body, or malformed or oversized success answer | Retry within the Step policy |
| Invalid local input or credentials, malformed stored credential material, or a connection that needs reauthorization, is missing or no longer selected, or that the credential broker refused | `defect` |
| HTTP 408, 429, 5xx, transport interruption, or any other credential lookup failure, such as an unavailable broker or a connection that is not configured yet | Retry until the default budget ends, then Flow failure |

Every non-happy branch is optional. The example wires only the happy branch;
an unwired optional outcome fails the Flow. Provider error response text and
credentials never enter a Dex result, receipt, Stream, or log.

## Inboxes

`CreateInbox` uses bounded `limited` retries and reads back by inbox email
after an unknown send. Get/list, absolute name updates, and deletion are
safe. Forwarding provisions a receiving address when the team has an inbound
domain. The runnable [`create-inbox` example](go/examples/create-inbox/README.md)
exercises creation through a real Dex Worker and generated provider mock.

## Automations

`CreateAutomation` and `DuplicateAutomation` use bounded `limited` retries.
Create reads back matching name, status, and graph after an unknown send.
Get/list, absolute updates, deletion, stop, and run status reads are safe.
Results omit automation step configurations, run outputs, and errors because
they can contain message content. The runnable
[`create-automation` example](go/examples/create-automation/README.md)
exercises graph creation through a real Dex Worker and generated provider mock.

## Automation events

`CreateEvent` and `SendEvent` use bounded `limited` retries. Create reads
back the name and schema after an unknown send; a delivery may be repeated
at most three times. Get/list, absolute schema updates, and deletion are
safe. `UpdateEvent` can clear the schema with `clearSchema`. Event payloads
are accepted as inputs but never returned by the connector. The runnable
[`create-event` example](go/examples/create-event/README.md) exercises the
create path through a real Dex Worker and generated provider mock.

## Webhooks

`CreateWebhook` and `ReplayWebhookEvent` use bounded `limited` retries;
create reads back matching endpoint and event subscriptions. Get/list,
absolute updates, deletion, and delivery history reads are safe. Webhook
results omit signing secrets, event payloads, and receiver response bodies.
Secret rotation is not exposed because the only useful response is a new
signing secret, which must not enter Dex Results. The runnable
[`create-webhook` example](go/examples/create-webhook/README.md) exercises
creation through a real Dex Worker and generated provider mock.

## Suppressions

`CreateSuppression` and `BatchAddSuppressions` use bounded `limited` retries
and read back addresses after an unknown send. Get/list, single delete, and
batch removal are safe operations. Batch inputs support up to 100 addresses
or IDs. The runnable [`create-suppression` example](go/examples/create-suppression/README.md)
exercises the create path through a real Dex Worker and generated provider mock.

## Templates

`CreateTemplate` and `DuplicateTemplate` use bounded `limited` retries;
create reads back matching template metadata and HTML after an unknown send.
Get/list, absolute updates, delete, and publish are safe operations. Template
read results omit message bodies and variable fallbacks. The runnable
[`create-template` example](go/examples/create-template/README.md) exercises
the create path through a real Dex Worker and generated provider mock.

## Account observability

`GetUsage`, `ListLogs`, and `GetLog` are safe reads. Usage exposes daily and
monthly counters; the optional `period` input can select one period. Log
results deliberately omit provider request and response bodies because those
can contain credentials or message content. The runnable
[`account-usage` example](go/examples/account-usage/README.md) verifies the
query through a real Dex Worker and generated provider mock.

## Inbox agents and labels

`GetInboxAgent` exposes tone and enabled actions but deliberately omits
instructions, which may contain sensitive content. `UpdateInboxAgent` makes
absolute changes and supports explicit clears. Label listing and retrieval
are safe reads, as are absolute label updates and deletion. `CreateInboxLabel`
uses bounded `limited` retries and reads back the unique case-insensitive
label name before another send. The runnable
[`create-inbox-label` example](go/examples/create-inbox-label/README.md)
exercises label creation through a real Dex Worker and generated provider mock.

## Inbox threads and messages

`ListInboxThreads`, `SearchInboxThreads`, and `GetInboxThread` expose
conversation metadata. `UpdateInboxThread` changes read state or folder;
`DeleteInboxThread` moves the thread to trash. Add, set, and remove label
operations are safe to repeat. Thread email reads omit message bodies,
attachments, and headers from Dex Results. `ReplyInboxThreadEmail` and
`ForwardInboxThreadEmail` use the provider's 24-hour idempotency key, so
unknown outcomes can repeat safely. The runnable
[`update-inbox-thread` example](go/examples/update-inbox-thread/README.md)
verifies one write through a real Dex Worker and generated provider mock.

## Inbox drafts

`ListInboxDrafts` and `GetInboxDraft` expose metadata without message bodies
or attachments. `CreateInboxDraft` and `SendInboxDraft` use Resend's
24-hour idempotency key and safe retry tier. Absolute `UpdateInboxDraft`
fields and `DeleteInboxDraft` are also safe to repeat. Attachment upload is
outside this JSON example because it requires binary content or remote URL
retrieval. The runnable
[`create-inbox-draft` example](go/examples/create-inbox-draft/README.md)
verifies draft creation through a real Dex Worker and generated provider mock.

## Domain claims

`CreateDomainClaim` starts an ownership claim with bounded `limited`
retries and reads back the domain name and claim before another send.
`GetDomainClaim` and `VerifyDomainClaim` are safe to repeat. A claim's TXT
challenge is intended for public DNS. The runnable
[`create-domain-claim` example](go/examples/create-domain-claim/README.md)
verifies claim creation through a real Dex Worker and generated provider mock.

## Mocks

`resendmock.New(t, "mock")` binds the default manifest answers and the
generated `zz_generated_mock_test.go` strictly decodes every fixture. The
checked-in [`workflow_mock_integration_test.go`](go/examples/welcome-email/flow/workflow_mock_integration_test.go)
uses the same generated mock against a real Dex Worker in CI. Its start looks
like this runnable source:

```go
mock := resendmock.New(t, ConnectionName)
flow := NewFlow(mock.Connection())
```

## Provider documentation and verification

- [https://resend.com/docs/api-reference/emails/send-email](https://resend.com/docs/api-reference/emails/send-email)
- [https://resend.com/docs/api-reference/emails/retrieve-email](https://resend.com/docs/api-reference/emails/retrieve-email)
- [https://resend.com/docs/api-reference/emails/list-emails](https://resend.com/docs/api-reference/emails/list-emails)
- [https://resend.com/docs/api-reference/contacts/list-contacts](https://resend.com/docs/api-reference/contacts/list-contacts)
- [https://resend.com/docs/api-reference/domains/list-domains](https://resend.com/docs/api-reference/domains/list-domains)
- [https://resend.com/docs/api-reference/contacts/update-contact](https://resend.com/docs/api-reference/contacts/update-contact)
- [https://resend.com/docs/api-reference/contacts/delete-contact](https://resend.com/docs/api-reference/contacts/delete-contact)
- [https://resend.com/docs/api-reference/domains/delete-domain](https://resend.com/docs/api-reference/domains/delete-domain)
- [https://resend.com/docs/api-reference/emails/update-email](https://resend.com/docs/api-reference/emails/update-email)
- [https://resend.com/docs/api-reference/emails/cancel-email](https://resend.com/docs/api-reference/emails/cancel-email)
- [https://resend.com/docs/api-reference/contacts/create-contact](https://resend.com/docs/api-reference/contacts/create-contact)
- [https://resend.com/docs/api-reference/domains/create-domain](https://resend.com/docs/api-reference/domains/create-domain)
- [https://resend.com/changelog/idempotency-keys](https://resend.com/changelog/idempotency-keys)

The HTTP unit tests verify request shapes and local classification against
an `httptest` server. Provider authorization, live API response variations,
and real Dex integration remain unverified locally. CI runs the mock backed
real Dex test; a user-controlled live connection is still needed to confirm
the provider account and permissions.
