# LinkedIn Ads connector for Python

Use typed Step factories for all eight LinkedIn Ads queries. The [connector guide](../README.md) describes OAuth setup, paging, status filters, and resource IDs. Applications supplying custom connection bindings through `new_connection_with_operations` must supply all eight queries.

The [runnable examples](examples/accounts/README.md) use the static `linkedin-ads` connection. Run `uv sync --locked` followed by `uv run ruff check src tests examples`, `uv run mypy --strict src examples`, and `uv run pytest tests` from this directory. Tests replay Go-recorded provider scenarios. Live LinkedIn OAuth and API behavior remain unverified.
