# Google Tag Manager for Dex Python

This package implements all 19 Google Tag Manager queries with a renewable Google OAuth connection. Applications supplying custom bindings through `new_connection_with_operations` must provide all 19 operations. Resource queries return bounded identities and display names. See the [connector guide](../README.md) for Google Cloud setup.

The runnable [accounts and resource inspection Flows](examples/accounts/README.md) uses the static `google-tag-manager` Dex Web connection. From this package run `uv sync --group dev`, `uv run pytest tests`, `uv run ruff check src tests examples`, and `uv run mypy src examples`. Go-recorded provider decisions replay in `tests/test_conformance.py`. Live Google authorization remains unverified.
