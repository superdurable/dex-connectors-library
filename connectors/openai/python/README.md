# OpenAI connector for Python

The package implements all nine OpenAI connector operations with the branches, defaults, and failure classification of the Go module. It requires `dex-connectors-sdk==0.14.0` and `dex-python-sdk>=1.28.0`. The custom `new_connection_with_operations` constructor requires handlers for all nine operations in version 0.3.0.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `createResponse` | `new_create_response_step` | `completed` | `failed`, `providerRejected`, `uncertain`, `defect` |
| `retrieveResponse` | `new_retrieve_response_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `deleteResponse` | `new_delete_response_step` | `deleted` | `notFound`, `providerRejected`, `defect` |
| `createConversation` | `new_create_conversation_step` | `created` | `providerRejected`, `uncertain`, `defect` |
| `retrieveConversation` | `new_retrieve_conversation_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `updateConversation` | `new_update_conversation_step` | `updated` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `deleteConversation` | `new_delete_conversation_step` | `deleted` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listFiles` | `new_list_files_step` | `found` | `providerRejected`, `invalidResponse`, `defect` |
| `deleteFile` | `new_delete_file_step` | `deleted` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |

## createResponse retries

The Responses API does not deduplicate create requests, so `createResponse`
fences every retry with its own Dex heartbeat checkpoint. Keep the Step's
manifest sync Execute durability, and record no other heartbeats in that Step.

- An attempt that observed a response ID reads that response back instead of
  creating another one, polling `queued` and `in_progress` until five seconds
  before the Execute deadline.
- Each checkpoint carries `sendCount`, the possibly billed creates so far.
  503, 429, a connection refused before sending, and a definite refusal add
  none; a `cancelled` response counts, since it may be billed.
- Every other unconfirmed outcome without a response ID (408, 409, a 3xx,
  another 4xx, a 5xx other than 503, or an ambiguous transport failure)
  retries and resends while possible creates stay below the send cap of 3,
  and selects `uncertain` at the cap. A read-back that cannot confirm a known
  response selects `uncertain`.
- A 2xx answer created a response: when it yields no readable response ID (an
  unreadable, oversized, or cut-off body, or a stream that ends before naming
  the response), the operation selects `uncertain` at once and never resends.

The manifest retry policy allows eight attempts within fifteen minutes; the
send cap still allows at most three billed creates.

## Streaming and structured output

Passing `progress_stream` or `text_stream` to `new_create_response_step` makes
OpenAI stream the response. Lifecycle events become progress, text deltas are
appended to the text Stream best effort, and the terminal event selects the
branch. `maxResponseBytes` bounds the whole stream and `maxSseEventBytes` one
event; after either limit the connector drains the stream and reads the stored
response back when its ID was observed.

`StructuredOutput` sends a JSON Schema `text.format`; the completed
`output_text` is then the JSON value.

## Authorization and configuration

Create a Dex Web connection as described in the
[connector README](../README.md). The API key travels only in the
`Authorization` header. The `modelPicker` configuration UI unit
(`UI_UNIT_MODEL_PICKER`, port `UI_MODEL_PICKER_PORT_MODEL`) lets Dex Web store
a per-Step model; a blank model uses the connection's model.

## Example

[`examples/summarize_text`](examples/summarize_text/flow.py) records the
request, creates a summary with streamed text and a model picker, and records
the outcome. Run the Worker with
`uv run python -m examples.summarize_text.worker` after `dexcli dev` has loaded
a project containing the `openai-api` connection.

## Stored resources example

The Worker also registers the seven Flows in [`examples/summarize_text/operations.py`](examples/summarize_text/operations.py). Start a Flow by its type with a unique Flow ID. Use IDs from the project bound to the `openai-api` connection. Creating a conversation can retry within the configured send cap. File deletion also removes the file from vector stores.

| Flow type | Example input |
| --- | --- |
| `OpenAIDeleteResponsePython` | `{"responseId":"resp_001"}` |
| `OpenAICreateConversationPython` | `{"metadata":{"topic":"demo"}}` |
| `OpenAIRetrieveConversationPython` | `{"conversationId":"conv_001"}` |
| `OpenAIUpdateConversationPython` | `{"conversationId":"conv_001","metadata":{"topic":"demo"}}` |
| `OpenAIDeleteConversationPython` | `{"conversationId":"conv_001"}` |
| `OpenAIListFilesPython` | `{"purpose":"user_data","limit":20}` |
| `OpenAIDeleteFilePython` | `{"fileId":"file_001"}` |

## Tests

`openaimock.Mock` scripts all operations and defaults to the manifest's
default answers. Run `uv run pytest tests` for fencing, streaming, read-back,
and manifest contract checks. With `dexcli dev` running, run
`DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:34701 uv run pytest integration examples/summarize_text/integration_test.py` to drive the
example through a real Dex Worker with a scripted provider transport. The
Python mock checks create requests and strict structured answers with the SDK
text generation validator, matching the Go connector's mock contract.

`uv run pytest tests/test_conformance.py` replays the Go-recorded provider
scenarios for all nine operations. Live OpenAI authorization and provider behavior
have not been verified.
