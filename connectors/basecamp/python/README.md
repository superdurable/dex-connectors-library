# Basecamp connector for Python

This package implements 14 Basecamp reads and 27 resource Mutations with the shared [manifest](../connector.yaml) and Go-recorded provider scenarios. See the [connector guide](../README.md) for OAuth setup and local pagination behavior. The [runnable account Flow](examples/accounts/README.md) uses the static `basecamp` Dex Web connection.

Run `uv sync --locked`, `uv run ruff check .`, `uv run mypy --strict src`, and `uv run pytest tests` from this directory. Live Basecamp authorization and provider changes require an authorized account.

The [resource read Flow](examples/accounts/README.md#read-an-account-resource) also lists and reads projects, schedules, messages, people, to-do lists, and to-dos.

The [resource action Flow](examples/accounts/README.md#change-a-resource) updates resources, publishes messages, changes project membership, and applies status and position changes. A temporary refusal retries with the same Dex call identity.

The [to-do and calendar update examples](examples/accounts/README.md#replace-a-to-do-or-schedule-entry) accept the complete editable state.

The [creation and enrollment Flows](examples/accounts/README.md#create-resources-and-enroll-people) support bounded sends for all five resource types and account invitations.
