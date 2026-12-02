# Stored summary example

Run `npm run example:summarize` from `connectors/openai/typescript` after configuring the `openai-api` connection in Dex Web. The Worker registers `OpenAISummarizeTextTS`, validates text up to 64 KiB, creates one stored OpenAI Response, and returns its ID, summary, model, status, and usage. The Step uses synchronous Execute durability and a heartbeat checkpoint to prevent duplicate billed create calls. A rejected or uncertain response fails the Flow through its unwired optional branch.

Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex gRPC address. The integration test uses a local provider on an operating-system-assigned port and a real `dexcli dev` Worker and Client path. Live OpenAI provider behavior is unverified.

## Stored resources example

The Worker also registers the seven Flows in [`operations.ts`](operations.ts). Start a Flow by its type with a unique Flow ID. Use IDs from the project bound to the `openai-api` connection. Creating a conversation can retry within the configured send cap. File deletion also removes the file from vector stores.

| Flow type | Example input |
| --- | --- |
| `OpenAIDeleteResponseTypeScript` | `{"responseId":"resp_001"}` |
| `OpenAICreateConversationTypeScript` | `{"metadata":{"topic":"demo"}}` |
| `OpenAIRetrieveConversationTypeScript` | `{"conversationId":"conv_001"}` |
| `OpenAIUpdateConversationTypeScript` | `{"conversationId":"conv_001","metadata":{"topic":"demo"}}` |
| `OpenAIDeleteConversationTypeScript` | `{"conversationId":"conv_001"}` |
| `OpenAIListFilesTypeScript` | `{"purpose":"user_data","limit":20}` |
| `OpenAIDeleteFileTypeScript` | `{"fileId":"file_001"}` |

Run `npm run test:integration` against `dexcli dev` to exercise the stored-resource Flows with recorded provider responses.
