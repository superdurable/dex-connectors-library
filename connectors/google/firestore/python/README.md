# Cloud Firestore connector for Python

Use typed Step factories for all eight Firestore operations. The [connector guide](../README.md) describes OAuth setup, REST Value JSON, and create retry behavior. Applications supplying custom operations through `new_connection_with_operations` must bind all eight.

The [runnable examples](examples/documents/README.md) use the static `google-firestore` connection. Run `uv sync --locked` and then `uv run ruff check src tests examples`, `uv run mypy --strict src examples`, and `uv run pytest tests` from this directory. The tests replay Go-recorded provider attempts. Live Google OAuth and Firestore API calls remain unverified.
