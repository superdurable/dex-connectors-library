# Teamwork.com Python connector

Install with `pip install dex-connector-teamwork==0.2.0`. The package implements all nine [Teamwork.com operations](../README.md). Use the site HTTPS root and an API token with permissions for the operations you run. [Teamwork.com connection setup](../README.md#connect)

The [example Worker](examples/task_inspection/README.md) uses the static connection name `teamwork`. Task and project creation use a cap on possible sends. When Teamwork does not confirm creation within the cap, the operation selects `uncertain`. Rename operations replace the exact name, and task deletion treats a definite HTTP 404 as already absent.

Custom connections passed to `new_connection_with_operations` must provide all nine operations. Run `uv run pytest tests` for Go-recorded provider conformance. The example integration tests run against real Dex with recorded responses. Live Teamwork.com authorization and provider behavior remain unverified.
