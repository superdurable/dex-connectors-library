# Dropbox Sign Python signature request inspection

This runnable Flow calls `getSignatureRequest` through the static `dropbox-sign` connection, persists the selected request status, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections as described in the [connector README](../../README.md).

From `connectors/dropbox/sign/python`, run `uv run python -m examples.signature_request_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `DropboxSignSignatureRequestInspectionPython` with a unique Flow ID and input `{"signatureRequestId":"fa5c8a0b0f492d768749333ad6fcc214c111e967"}`. Replace the sample ID with one returned by the Dropbox Sign API.

Run the real Dex integration scenario with `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest examples/signature_request_inspection/integration_test.py`.


## Signature request and template Flows

The same Worker registers the Flows in [`operations.py`](operations.py). Start them by Flow type with a Dex Client and the matching JSON input. Substitute IDs returned by your Dropbox Sign account. The example send inputs enable test mode.

| Flow type | Example input |
| --- | --- |
| `DropboxSignListSignatureRequestsPython` | `{"page":2,"pageSize":1,"query":"title:Agreement"}` |
| `DropboxSignSendSignatureRequestPython` | `{"fileUrls":["https://example.com/agreement.pdf"],"message":"Please review","signers":[{"emailAddress":"ada@example.com","name":"Ada Lovelace"}],"subject":"Please sign","testMode":true,"title":"Example agreement"}` |
| `DropboxSignSendSignatureRequestWithTemplatePython` | `{"message":"Please review","signers":[{"emailAddress":"ada@example.com","name":"Ada Lovelace","role":"Client"}],"subject":"Please sign","templateIds":["template-1"],"testMode":true,"title":"Example agreement"}` |
| `DropboxSignCancelIncompleteSignatureRequestPython` | `{"signatureRequestId":"fa5c8a0b0f492d768749333ad6fcc214c111e967"}` |
| `DropboxSignRemindSignatureRequestPython` | `{"emailAddress":"ada@example.com","signatureRequestId":"fa5c8a0b0f492d768749333ad6fcc214c111e967"}` |
| `DropboxSignUpdateSignerNamePython` | `{"name":"Ada Lovelace","signatureId":"signature-1","signatureRequestId":"fa5c8a0b0f492d768749333ad6fcc214c111e967"}` |
| `DropboxSignListTemplatesPython` | `{"page":1,"pageSize":20,"query":"Example"}` |
| `DropboxSignGetTemplatePython` | `{"templateId":"template-1"}` |
| `DropboxSignDeleteTemplatePython` | `{"templateId":"template-1"}` |

Use public HTTPS document URLs without credentials or query tokens, and copy signer role names from the selected template. Cancellation queues a job. Confirm completion from the Dropbox Sign cancellation event. Template deletion is permanent.

Select a Flow type when generating the strict 2.0 graph.
Run this command from the Python package directory.

```sh
dexcli visualize examples/signature_request_inspection/operations.py --flow DropboxSignGetTemplatePython --python .venv/bin/python \
  --schema-version 2.0 --lint app --json --out - --open=false
```
