# Braze Python connector

Install with `pip install dex-connector-braze==0.2.0`. The package implements all eight [Braze operations](../README.md), including profile reads and writes, marketing identity lists, and targeted campaign and Canvas sends. Configure the regional REST endpoint and an API key with the permissions for the operations you use. [Braze connection setup](../README.md)

The [example Worker](examples/profile_inspection/README.md) uses the static connection name `braze`. Profile updates submit only supplied absolute attributes. Each send targets one existing user and uses the configured send cap. An unconfirmed outcome at the cap selects `uncertain`.

Custom connections passed to `new_connection_with_operations` must provide all eight operations. Run `uv run pytest tests` for Go-recorded provider conformance. The example integration tests run against real Dex with recorded responses. Live Braze authorization and provider behavior remain unverified.
