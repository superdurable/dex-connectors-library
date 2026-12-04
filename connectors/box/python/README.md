# Box connector for Python

The package implements all 17 Box operations for file and folder metadata, search, sharing, creation, copying, deletion, and bounded uploads and downloads. The [connector README](../README.md) documents the OAuth setup, size limits, and provider behavior.

`downloadFile` returns bounded Base64 content. `uploadFile` replaces an existing file's current content by numeric file ID, skips an already identical file, and reads back ambiguous outcomes, retrying when read-back cannot confirm the content. Optional branches fail the Flow unless wired explicitly. The [file-download example](examples/file_download/README.md) provides a runnable Worker and typed Flow.

Run `uv sync --locked --project connectors/box/python`, `uv run --project connectors/box/python pytest connectors/box/python/tests`, and `uv run --project connectors/box/python mypy --strict connectors/box/python/src` from the repository root. Provider behavior is replayed from `conformance/connectors/box/scenarios.json`. Live Box authorization remains unverified.

The [example Worker](examples/file_download/README.md) registers the management Flows with the static `box` connection. Custom connections built with `new_connection_with_operations` now supply the complete operation set.
