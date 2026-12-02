# Upstash Redis Python connector

Install with `pip install dex-connector-upstash-redis==0.2.0`. The package implements all eight [connector operations](../README.md).
Use a read-only REST token for queries or a standard token for writes, following the [connection setup](../README.md).

The [runnable example](examples/key_lookup/README.md) includes typed Flows for all operations. It uses `new_set_key_step` to replace a string with an optional absolute expiration. List pushes and publications can be repeated within the configured send cap. They select `uncertain` when the cap is reached and acceptance remains unknown.

Custom connections passed to `new_connection_with_operations` must provide all eight operations. Run `uv run pytest tests` for provider conformance. The examples have run through local Dex with recorded provider responses. Live Upstash authorization and provider behavior remain unverified.
