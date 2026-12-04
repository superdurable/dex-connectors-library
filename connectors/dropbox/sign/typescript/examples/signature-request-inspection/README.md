# Dropbox Sign TypeScript signature request inspection

This runnable Flow calls `getSignatureRequest` through the static `dropbox-sign` connection and persists the selected request status. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections as described in the [connector README](../../README.md).

From `connectors/dropbox/sign/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <signature-request-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

Run the real Dex integration scenario with `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration`.


## Signature request and template Flows

The same Worker registers the Flows in [`operations.ts`](operations.ts). Start them by Flow type with a Dex Client and the matching JSON input. Substitute IDs returned by your Dropbox Sign account. The example send inputs enable test mode.

| Flow type | Example input |
| --- | --- |
| `DropboxSignListSignatureRequestsTypeScript` | `{"page":2,"pageSize":1,"query":"title:Agreement"}` |
| `DropboxSignSendSignatureRequestTypeScript` | `{"fileUrls":["https://example.com/agreement.pdf"],"message":"Please review","signers":[{"emailAddress":"ada@example.com","name":"Ada Lovelace"}],"subject":"Please sign","testMode":true,"title":"Example agreement"}` |
| `DropboxSignSendSignatureRequestWithTemplateTypeScript` | `{"message":"Please review","signers":[{"emailAddress":"ada@example.com","name":"Ada Lovelace","role":"Client"}],"subject":"Please sign","templateIds":["template-1"],"testMode":true,"title":"Example agreement"}` |
| `DropboxSignCancelIncompleteSignatureRequestTypeScript` | `{"signatureRequestId":"fa5c8a0b0f492d768749333ad6fcc214c111e967"}` |
| `DropboxSignRemindSignatureRequestTypeScript` | `{"emailAddress":"ada@example.com","signatureRequestId":"fa5c8a0b0f492d768749333ad6fcc214c111e967"}` |
| `DropboxSignUpdateSignerNameTypeScript` | `{"name":"Ada Lovelace","signatureId":"signature-1","signatureRequestId":"fa5c8a0b0f492d768749333ad6fcc214c111e967"}` |
| `DropboxSignListTemplatesTypeScript` | `{"page":1,"pageSize":20,"query":"Example"}` |
| `DropboxSignGetTemplateTypeScript` | `{"templateId":"template-1"}` |
| `DropboxSignDeleteTemplateTypeScript` | `{"templateId":"template-1"}` |

Use public HTTPS document URLs without credentials or query tokens, and copy signer role names from the selected template. Cancellation queues a job. Confirm completion from the Dropbox Sign cancellation event. Template deletion is permanent.

Select a Flow type when generating the strict 2.0 graph.
Run this command from the example directory after the package setup above.

```sh
dexcli visualize operations.ts --flow DropboxSignGetTemplateTypeScript --language typescript \
  --schema-version 2.0 --lint app --json --out - --open=false
```
