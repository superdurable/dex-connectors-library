# Oracle NetSuite connector for Python

This package implements all ten customer and vendor operations in the shared [manifest](../connector.yaml). The [runnable Flows](examples/customer_inspection/README.md) use the static `oracle-netsuite` Dex Web connection. The [connector guide](../README.md) covers OAuth and retry behavior.

Run `uv sync --locked`, `uv run ruff check .`, `uv run mypy --strict src`, and `uv run pytest tests` from this directory. Live Oracle NetSuite authorization and Dex Web field rendering have not been verified.
