# OpenAI Connector

Moved from `github.com/superdurable/dex-connectors-library/connectors/openai`.

The OpenAI connector supports Go, Python, and TypeScript for stored responses, conversations, and file metadata. It uses the
[OpenAI Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create).
It provides:

- `openai.NewCreateResponseStep` for creation of a stored
  Response, with JSON Schema structured output, SSE text, progress, usage,
  and explicit uncertainty;
- `openai.NewRetrieveResponseStep` for query-first reconciliation of a stored
  Response.
- Operation-specific Steps to delete a stored response, create, retrieve, update, and delete a conversation, and list or delete files.

Text generation Steps that need no stored Response use the
[llm connector](../superdurable/llm/README.md) with `provider: openai`. Its
provider-neutral `generateText` runs the same OpenAI models with `store:
false`, and an application switches providers by changing only the
connection.

Install a published component release:

```bash
go get github.com/superdurable/dex-connectors-library/connectors/openai/go@v0.25.1
```


The Python package is [`dex-connector-openai`](python/README.md), imported as
`dex_connectors.openai`.
The TypeScript package is [`@superdurable/connector-openai`](typescript/README.md). Its [summarize-text Flow](typescript/examples/summarize-text/workflow.ts) is a runnable Dex application using the `openai-api` connection.
## Connection

The connection kind is `openai-api-key`. Its one secret field, `api_key`, is
an OpenAI API key from the OpenAI platform. The connector sends it only as an
`Authorization: Bearer` header to the connection's `endpoint`, and keeps it
out of Results, Failures, Receipts, Streams, and formatted values.

An application declares the connection in `dex-app.yaml`, Dex Web
**Connections** renders the manifest form and saves the settings and the key
in the project configuration, and the application opens the typed Connection
once at startup, as
[`examples/summarize-text/main.go`](go/examples/summarize-text/main.go) does:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := openai.NewProjectConnection(project, summarizetext.ConnectionName)
if err != nil {
	return err
}
```

[`sdkgo/projectconfig`](../../sdkgo/projectconfig/README.md#application-loading)
documents the `DEX_PROJECT_*` environment that `LoadFromEnvironment` reads.
Credentials are reread before every provider call, so a replaced key takes
effect without a restart. Configuration is captured at startup:

| Field | Default | Meaning |
| --- | --- | --- |
| `model` | `gpt-6-sol` | Model that `createResponse` sends when its request names none. A request's optional `Model` overrides it; omit it or leave it empty to use this default. |
| `endpoint` | `https://api.openai.com/v1` | Base URL each operation appends its path to, such as `/responses`. HTTPS is required except for loopback test servers. |
| `maxResponseBytes` | `8388608` (8 MiB) | Largest response, counting every byte of a stream. Each streamed text delta carries about 260 bytes of event framing, so 8 MiB holds roughly 30,000 streamed output tokens. When a `createResponse` stream grows larger, the connector reads it to the end and reads the stored Response back if its ID was observed, or otherwise selects `uncertain` without resending, because the `2xx` stream already created a Response. A larger non-streamed `createResponse` response is handled the same way, and a larger `retrieveResponse` response selects `invalidResponse`. |
| `maxSseEventBytes` | `1048576` (1 MiB) | Largest server-sent event. The final Responses event repeats the whole Response, so raise it for very long outputs. An oversized event is handled like an oversized stream. |

OpenAI's [models page](https://developers.openai.com/api/docs/models)
recommends [GPT-6 Sol](https://developers.openai.com/api/docs/models/gpt-6-sol)
to balance intelligence and cost, at $2 input and $10 output per million
tokens; GPT-6 Luna costs less and GPT-6 Astra is the most capable.

`openai.WithHTTPClient` supplies a custom transport, such as a proxy; the
default client times out after two minutes. Tests point `endpoint` at a
loopback fake provider, such as `textgentest.FakeProvider`.

## Create a stored Response

The [summarize-text Flow](go/examples/summarize-text/flow/workflow.go) wires the
Step and streams the summary to its text Stream:

```go
dex.DefineStep(openai.NewCreateResponseStep(openai.CreateResponseStepConfig[SummaryRequest]{
	StepType: summarizeTextStepType, ConnectionName: ConnectionName,
	Annotations: sdkgo.StepAnnotations{
		GroupID: "summary", GroupLabel: "Summary",
		Explanation: "Store an OpenAI Response that summarizes the submitted text, streaming the summary while it is written.",
	},
	ConfigurationUI: sdkgo.ConnectorConfigurationUI{Units: []sdkgo.ConnectorUIUnit{{
		ID: "summaryModel", UnitID: openai.UIUnitModelPicker, Label: "Summary model",
		Description: "Choose the OpenAI model that writes the summary from OpenAI's live model list, or keep the connection's model, which an empty pick uses.",
		Bindings:    []sdkgo.ConnectorUIBinding{{Port: openai.UIModelPickerPortModel, JSONPointer: "/model"}},
	}}},
	Connection:          flow.connection,
	MapToOperationInput: flow.MapToCreateRequest,
	TextStream:          &summaryTextStream,
	Completed:           sdkgo.GoTo(recordSummaryOutcome{}),
})),
```

Every Step config sets `ConnectionName` to the name of its Connection, which
the generated factory checks when the Flow registers.

```go
func (flow *Flow) MapToCreateRequest(request SummaryRequest) openai.CreateRequest {
	return openai.CreateRequest{
		Model:        flow.summaryModel.Model,
		Instructions: "Summarize the user's text in at most three sentences. Use only facts stated in the text.",
		Input:        request.Text,
	}
}
```

The request maps to the documented `POST /responses` body: `model`,
`input`, `instructions`, and, with `StructuredOutput`, `text.format`
`json_schema` with its `strict` flag. The Call ID, which every Receipt holds,
is sent as the `X-Client-Request-Id` header that the
[API reference](https://developers.openai.com/api/docs/api-reference/introduction)
describes under *Debugging requests*: OpenAI records it, so a support request
can name it when no `x-request-id` was received. The Responses API documents
no deduplication of create requests, so the connector itself keeps a retried
attempt from creating a second Response; see
[Stored Responses](#stored-responses).

## Choose a model per Step

The connector ships a Connector Studio bundle with one configuration unit,
`modelPicker` (`openai.UIUnitModelPicker`, output port
`openai.UIModelPickerPortModel`). A Flow adds it to a Step's
`ConfigurationUI`, as the Step above does, and Dex Web **Connections** then
shows a tab for that Step. The tab lists models live through the bundle's
`listModels` command, `GET https://api.openai.com/v1/models`, which the Dex
Web broker runs with the stored key as a bearer token; the key never reaches
the browser frame. Because the list is live, a model OpenAI adds appears
without a connector release. The list host stays `api.openai.com` even when
the connection's `endpoint` points elsewhere.

Models are shown newest first, with any announced shutdown date. Models whose
ID names a family that the Responses API does not serve for text, such as
embedding, speech, transcription, realtime, image, moderation, search, and
legacy completion models, and models past their `shutdown_date`, stay behind
**Show all models**. A fine-tuned `ft:` model is judged by its base model, not
its suffix, so `ft:gpt-4.1-mini:acme:research-bot:abc` stays listed. The user
can also keep the connection's model, which saves an empty `model`, or type
any model ID when listing fails.

The application reads the pick once at startup and passes it as the request
`Model`; restart it after saving a pick. The example reads it like this:

```go
loaded, err := provider.LoadOperationConfiguration[summarizetext.SummaryModelConfiguration](
	configuration, summarizetext.SummaryModelConfigurationRef(),
)
if errors.Is(err, projectconfig.ErrObjectNotFound) {
	return summarizetext.SummaryModelConfiguration{}, nil
}
```

## Stored Responses

Create one `openai.Connection` from a configured client and logical
`sdkgo.ConnectionRef`, then pass it to the operation-specific factory.
The generated connection type prevents cross-connector wiring and rejects
serialization.

Applications own and register the Result Attribute and any structured/text
Dex Streams. Stream data is best-effort; the committed Result and branch are
authoritative.

`CreateResponse` keeps `failed` for an actual failed or incomplete OpenAI
response. Other conclusive API refusals use `providerRejected`.
`RetrieveResponse` additionally exposes `notFound` and `invalidResponse`.
Invalid local input or connection configuration uses the standard `defect`
branch, while an ambiguous dispatched mutation uses `uncertain`.

When a factory supplies progress or text Streams, `CreateResponse` sends
`stream=true`. Its bounded SSE reader accepts lifecycle, text-delta, completed,
failed, incomplete, and error events while ignoring unknown and malformed
events. The completed Response is authoritative for value and usage. OpenAI
cancels a synchronous Response when its connection closes, so the reader never
closes a healthy stream early: after a failed progress or text write it stops
writing Streams and reads on; after an `error` event, or a terminal event that
names another Response or none, it reads on to the stream's own terminal event
or its end; and after an oversized stream with a known Response ID it reads to
the end. A stream that ends without its own terminal event is reconciled by
reading the stored Response back. An `error` event does not show that no
Response was created, so a stream that never names its Response ID is an
unknown outcome, handled as below.

Retries are fenced by a checkpoint that the attempt records as Dex heartbeat
details: a dispatch marker before the request, then the Response ID as soon as
it is observed, or a permission to send again when the attempt proved that no
Response exists. Each checkpoint carries `sendCount`, the possibly billed
creates through its attempt. While the Response is queued or in progress, the
attempt polls `GET /responses/{id}` until shortly before its Execute timeout,
then returns Retry, and the next attempt reads the checkpointed Response back
instead of creating another. Without a known Response ID, `createResponse` is
a `limited` operation with `maxSends: 3` (override per Step with `MaxSends`):
an unknown outcome returns Retry while possible creates stay below the cap, so
the next attempt sends again, and selects `uncertain` at the cap. An unsent
request, HTTP 429 or 503, credentials the broker cannot load yet, or a definite
refusal does not count as a create; a `cancelled` Response counts, since it may
be billed. A refusal status counts as definite only when its error body was
read in full and names no Response ID; an oversized or cut off error body is
an unknown outcome. An error answer of any status whose body names a Response
ID means OpenAI created that Response: the ID is checkpointed and read back
like a `2xx` answer, and the create is never sent again. Dex may lose heartbeat
details, for example when the Dex Server stops during an attempt. Every attempt
a checkpoint cannot rule out then counts as a possible create, and a checkpoint
from an earlier release without `sendCount` counts every earlier attempt.

A `2xx` answer means OpenAI created the Response. When its ID cannot be read,
because the body is malformed, oversized, or cut off after the headers, the ID
is invalid, or a stream ends without naming the Response, the operation selects
`uncertain` at once and never sends again, even below the cap: the Response
exists, and without its ID it cannot be read back.

| Operation | Branch | Selected when |
| --- | --- | --- |
| `createResponse` | `completed` (required) | OpenAI completed the Response. |
| `createResponse` | `failed` | OpenAI returned a terminal `failed` or `incomplete` Response, streamed or not. |
| `createResponse` | `providerRejected` | A conclusive refusal of the first possible create: HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 with a complete error body that names no Response ID. |
| `createResponse` | `uncertain` | A request may have created a Response that cannot be confirmed: the send cap was reached with no Response ID observed, for example after HTTP 408, HTTP 409, a 3xx, another 4xx, or a 5xx other than 503; a `2xx` answer, streamed or not, did not yield a readable Response ID; a resend was refused after an earlier possible create; the Response has no recognized status; or reading it back returned 401, 403, 404, another 4xx other than 408, 409, or 429, or an unreadable body. |
| `createResponse` | `defect` | The input, the model, credentials, or connection configuration is invalid, or the connection needs reauthorization, on the first attempt; nothing is sent. Credentials the broker cannot load yet retry on every attempt without counting a create. On a later attempt, since an earlier create may exist, any lasting failure selects `uncertain`; a lasting credential failure while reading a known Response back selects `uncertain` too. |
| `retrieveResponse` | `found` (required) | The Response exists and was returned. |
| `retrieveResponse` | `notFound` | OpenAI returned 404. |
| `retrieveResponse` | `providerRejected` | Another conclusive refusal. |
| `retrieveResponse` | `invalidResponse` | The response is malformed or larger than `maxResponseBytes`. |
| `retrieveResponse` | `defect` | The Response ID, credentials, or connection configuration is invalid. |
| `deleteResponse` | `deleted` (required) | OpenAI confirms removal of the stored Response. |
| `deleteResponse` | `notFound` | The Response was already absent. |
| `deleteResponse` | `providerRejected` | OpenAI conclusively refused deletion. |
| `deleteResponse` | `invalidResponse` | The deletion receipt was malformed, inconsistent, or oversized. |
| `deleteResponse` | `defect` | The Response ID or credentials are invalid. |
| `createConversation` | `created` (required) | OpenAI stored the initial messages and metadata. This limited-tier write may send at most three times for one Call ID. |
| `createConversation` | `providerRejected`, `uncertain`, `defect` | OpenAI refused creation, a possible creation cannot be confirmed, or local input is invalid. |
| `retrieveConversation` | `found` (required), `notFound`, `providerRejected`, `invalidResponse`, `defect` | Read a conversation and classify absence or unusable data. |
| `updateConversation` | `updated` (required), `notFound`, `providerRejected`, `invalidResponse`, `defect` | Replace the complete metadata map; repeating the same replacement is safe. |
| `deleteConversation` | `deleted` (required), `notFound`, `providerRejected`, `invalidResponse`, `defect` | Remove a conversation; OpenAI retains its items. |
| `listFiles` | `found` (required), `providerRejected`, `invalidResponse`, `defect` | Read one bounded page of file metadata with optional purpose and cursor. File contents are never returned. |
| `deleteFile` | `deleted` (required), `notFound`, `providerRejected`, `invalidResponse`, `defect` | Remove a file; OpenAI also removes it from vector stores. |

HTTP 429 returns Retry for both operations, honoring a `Retry-After` given in
seconds or as an HTTP date, up to one hour. `retrieveResponse` also returns
Retry for HTTP 408 and 5xx. An unsent create request, HTTP
503, and a `cancelled` Response also retry `createResponse`, which then sends
a new request. Other create failures after the request may have been sent,
such as HTTP 408, HTTP 409, or another 5xx, resend below the send cap and
select `uncertain` at it when no Response ID is known: OpenAI offers neither a
create deduplication key nor a lookup of a Response by request. A read-back keeps polling through HTTP 408, 409, 429,
5xx, and transport failures within the attempt, then returns Retry with the
Response ID kept for the next attempt. The create request carries no
`Idempotency-Key`: [the Responses create reference](https://developers.openai.com/api/reference/resources/responses/methods/create)
documents no deduplication for it, and Go's `net/http` would resend a POST
that carries it on a reused connection. Receipts hold the `x-request-id` and
copy OpenAI's `x-ratelimit-{limit,remaining,reset}-{requests,tokens}` headers.

## Step defaults

| Operation | Execute durability | Execute timeout | Retry |
| --- | --- | --- | --- |
| `createResponse` | `sync` | 150 seconds | 2-second initial interval, backoff 2, 30-second maximum interval, 8 attempts, 15 minutes total; the send cap still allows at most 3 billed creates |
| `retrieveResponse` | `async` | 30 seconds | 1-second initial interval, backoff 2, 5-minute maximum interval, unlimited attempts, 1 hour total |
| `deleteResponse` | `async` | 30 seconds | Default retry policy; safe repeat on unknown outcomes |
| `createConversation` | `sync` | 30 seconds | Default retry policy; limited to three possible sends for one Call ID |
| `retrieveConversation` | `async` | 30 seconds | Default retry policy; safe read |
| `updateConversation` | `async` | 30 seconds | Default retry policy; safe metadata replacement |
| `deleteConversation` | `async` | 30 seconds | Default retry policy; safe deletion |
| `listFiles` | `async` | 30 seconds | Default retry policy; safe read |
| `deleteFile` | `async` | 30 seconds | Default retry policy; safe deletion |

The `createResponse` Step must keep `sync` durability, and its Flow must record
no heartbeats of its own in that Step. An async attempt that runs locally keeps
no heartbeat details, so every retry after it counts each earlier attempt as a
possible create and reaches the send cap sooner. The Step
records its checkpoint every 5 seconds, so the Dex default heartbeat timeout of
one minute, or any override of at least 10 seconds, holds during a silent
call.

After a `2xx` names a Response, the connector retries a failed response-ID
heartbeat write up to three times and returns the Response even if all writes
fail. A failed Dex Execute commit after those writes can lose the ID and permit
another billed create on a retry. OpenAI does not provide a create deduplication
key or a lookup by request ID; `createResponse` is limited-tier because a
duplicate billed call is acceptable within the send cap.

## Migrate from generateText

This release removes the `generateText` Query, `openai.NewGenerateTextStep`, and
the `GenerateTextRequest` and `GenerateTextResponse` aliases. Move each
generation Step to the [llm connector](../superdurable/llm/README.md): save an
`llm` connection with `provider: openai`, the same API key, and the same
`model`, and replace `openai.NewGenerateTextStep` with
`llm.NewGenerateTextStep`; the request and response types are the same
`textgen` types. The `model` field now names the model `createResponse` sends
when its request names none, where an empty request model selected `defect`
before.

## Test with openaimock

The generated `openaimock` package answers both operations' happy paths by
default. Pass its typed connection to the example Flow to test without an
OpenAI API key or response scripts:

```go
mock := openaimock.New(t, ConnectionName)
flow, client := startSummaryWorkerWithConnection(t, mock.Connection(), SummaryModelConfiguration{})
```

To give one Flow another answer, script it by Flow ID before the Flow runs:

```go
mock.CreateResponse().ForFlow(flowID).Respond(openaimock.CreateResponseCompleted(openai.Response{
	ID: "resp_scripted", Model: "gpt-6-luna", Status: "completed", OutputText: "Shipped on time.",
}, nil))
```

These snippets come from
[`workflow_mock_integration_test.go`](go/examples/summarize-text/flow/workflow_mock_integration_test.go).
Named cases cover incomplete stored Responses, missing IDs, and conclusive
provider refusals.

The mock runs three connector-owned checks on `createResponse`:

- A request that the real operation rejects locally selects `defect` with the
  real operation's failure kind and message, without failing the test or
  consuming a scripted answer: a missing `Input`, a `Model` that is not
  printable ASCII without spaces, and an `Input` or `StructuredOutput` that is
  not JSON serializable. A blank `Model` uses the connection's model. OpenAI
  judges the schema's content, so the mock does not.
- A `completed` answer must have `Status: "completed"` or no `Status`, for
  every request: the real operation selects `failed` for a `failed` or
  `incomplete` Response, so script one with `CreateResponseFailed`.
- A `completed` answer to a request with `StructuredOutput` must have
  `OutputText` that is exactly one JSON value: no Markdown fence and no text
  around it. The check skips a Response without `OutputText`, because a
  refusal carries none. OpenAI guarantees schema adherence only with
  `Strict: true`, so only then, and when the schema is in the portable subset
  that the llm connector also enforces (every property in `required`,
  `additionalProperties: false`, one type per node), must the value also match
  the schema. Without `Strict`, or with another schema, the mock checks the
  JSON syntax only. A mismatch fails the test and selects `defect`.

The default answers are plain text, so a Flow whose `createResponse` request
sets `StructuredOutput` needs a JSON answer. Script one with `Respond` for a
single call, or with `Default` for every call, using the same
`CreateResponseCompleted` case with `Status: "completed"` and JSON in
`OutputText`, such as `{"status":"shipped"}`. Answers on the `failed` branch,
such as the incomplete summary, carry partial text and are not checked.

## Example

The [summarize-text example](go/examples/summarize-text/README.md) runs one Flow
from Dex Web **Start Flow**: it persists the request, stores an OpenAI
Response that summarizes it while streaming the text. A `completed` Response
completes the Flow; the unwired `failed` branch fails it.

## Verify

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
```

The real Dex suites need a running `dexcli dev`:

```bash
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 GOWORK=off go test -tags=integration ./... -count=1
```

An opt-in live test makes one unbilled unknown-model request and one tiny
structured stored Response with the connection's default model. It reads a
dedicated key from the environment and never prints it:

```bash
OPENAI_CONNECTOR_TEST_API_KEY=... GOWORK=off go test -tags=live -run TestLive ./...
```

Set `OPENAI_CONNECTOR_TEST_MODEL` to test another model.
