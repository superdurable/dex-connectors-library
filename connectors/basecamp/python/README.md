# Basecamp connector for Python

This package implements 14 Basecamp reads and 13 resource Mutations with the shared [manifest](../connector.yaml) and Go-recorded provider scenarios. See the [connector guide](../README.md) for OAuth setup and local pagination behavior. The [runnable account Flow](examples/accounts/README.md) uses the static `basecamp` Dex Web connection.

Run `uv sync --locked`, `uv run ruff check .`, `uv run mypy --strict src`, and `uv run pytest tests` from this directory. Live Basecamp authorization and provider changes require an authorized account.

The [resource read Flow](examples/accounts/README.md#read-an-account-resource) also lists and reads projects, schedules, messages, people, to-do lists, and to-dos.

The [resource action Flow](examples/accounts/README.md#change-a-resource) applies one status or position change and returns the acknowledged resource ID and status. A temporary refusal retries with the same Dex call identity.
