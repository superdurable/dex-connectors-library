# Pinterest connector for TypeScript

This package implements all seven Pinterest board, section, and Pin Queries with the shared [manifest](../connector.yaml) and Go-recorded provider scenarios. See the [connector guide](../README.md) for OAuth setup and rate-limit behavior. The [example Worker](examples/pins/README.md) uses the static `pinterest` Dex Web connection.

Run `npm ci` and `npm run check` from this directory. Live Pinterest authorization and Dex Web field rendering have not been verified.
