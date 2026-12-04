# Reddit connector for Python

This package implements all nine read Queries and replays Go-recorded provider scenarios. See the [connector guide](../README.md) for OAuth setup, result fields, and retry behavior. Applications that use `new_connection_with_operations` must bind all nine operations.

The [runnable examples](examples/post/README.md) use the static `reddit` Dex Web connection. From this directory run `uv sync --locked`, then `uv run ruff check src tests examples`, `uv run mypy --strict src examples`, and `uv run pytest tests`. Live Reddit OAuth and provider API behavior remain unverified.
