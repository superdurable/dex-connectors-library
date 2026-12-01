# PandaDoc document Flows for Python

This runnable Flow calls `getDocument` through the static `pandadoc` connection, persists the selected document status, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections as described in the [connector README](../../../README.md).

From `connectors/pandadoc/python`, run `uv run python -m examples.document_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `PandaDocDocumentInspectionPython` with a unique Flow ID and input `{"documentId":"fANp5wW5EwY7AkiTkTGekZ"}`. Replace the sample ID with one returned by the PandaDoc API.

Run the real Dex integration scenario with `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest examples/document_inspection/integration_test.py`.

The Worker also registers five [document management Flows](documents.py). Search takes optional page and name filters. Create takes a template ID, title, and recipients assigned to template roles. Update replaces the draft name. Send accepts a draft ID, optional subject and message, and a `silent` flag. Delete takes one document ID. The integration test verifies that the create Flow recovers a single document by its call marker after an unknown response and that a send with a complete empty 204 response succeeds.

From the package directory, generate the create graph with `dexcli visualize examples/document_inspection/documents.py --flow PandaDocCreateDocumentPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out - --open=false`.
