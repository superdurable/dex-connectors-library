# Google BigQuery connector for Python

Use typed Step factories for all seven BigQuery Queries, including dataset and table metadata, bounded table rows, and read query jobs. See the [connector guide](../README.md) for OAuth setup, paging, and the required query billing ceiling. Applications supplying custom operations through `new_connection_with_operations` must bind all seven.

The [runnable examples](examples/datasets/README.md) use the static `google-bigquery` Dex Web connection. Run `uv sync --locked` and then `uv run ruff check src tests examples`, `uv run mypy --strict src examples`, and `uv run pytest tests` from this directory. Tests replay Go-recorded provider scenarios. Live Google OAuth and BigQuery API calls remain unverified.
