# Dropbox connector for Python

The Python package implements all ten Dropbox operations, including name search, folder creation, deletion, copy, and move. Use the generated `new_*_step` factories with the static `dropbox` connection. See the [connector README](../README.md) for the provider application, OAuth scopes, limits, and failure branches.

`downloadFile` returns bounded Base64 content. `uploadFile` accepts Base64 content, overwrites one absolute path with the same bytes on retry, and returns file identity. Optional branches fail the Flow unless wired explicitly. The [file examples](examples/file_lookup/README.md) provide a runnable Worker and typed Flows.

Run `uv sync --locked --project connectors/dropbox/python`, `uv run --project connectors/dropbox/python pytest connectors/dropbox/python/tests`, and `uv run --project connectors/dropbox/python mypy --strict connectors/dropbox/python/src` from the repository root. Provider behavior is replayed from `conformance/connectors/dropbox/scenarios.json`. Live Dropbox authorization remains unverified.

Custom operation bindings upgrading to version 0.3.0 must supply all ten operations. The built-in client binds them automatically.
