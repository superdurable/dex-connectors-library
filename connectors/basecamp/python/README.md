# Basecamp connector for Python

This package implements all 14 Basecamp reads with the shared [manifest](../connector.yaml) and Go-recorded provider scenarios. See the [connector guide](../README.md) for OAuth setup and local pagination behavior. The [runnable account Flow](examples/accounts/README.md) uses the static `basecamp` Dex Web connection.

Run `uv sync --locked`, `uv run ruff check .`, `uv run mypy --strict src`, and `uv run pytest tests` from this directory. Live Basecamp authorization and Dex Web field rendering have not been verified.

The [resource read Flow](examples/accounts/README.md#read-an-account-resource) also lists and reads projects, schedules, messages, people, to-do lists, and to-dos.
