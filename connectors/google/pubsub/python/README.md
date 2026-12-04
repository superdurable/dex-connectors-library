# PubSub connector for Python

This package implements all 13 Google Cloud Pub/Sub operations in the shared [manifest](../connector.yaml). The [runnable Flows](examples/topics/README.md) use the static `google-pubsub` Dex Web connection for topics, subscriptions, publishing, pulling, and acknowledgement. The [connector guide](../README.md) covers OAuth setup.

Run `uv sync --locked`, `uv run ruff check .`, `uv run mypy --strict src`, and `uv run pytest tests` from this directory. Live PubSub authorization and Dex Web field rendering have not been verified.
