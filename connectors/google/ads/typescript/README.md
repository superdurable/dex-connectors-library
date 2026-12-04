# Ads connector for TypeScript

This package implements customer discovery and all five campaign operations with the shared [manifest](../connector.yaml) and Go-recorded provider scenarios. See the [connector guide](../README.md) for OAuth setup. The [runnable customer and campaign Flows](examples/customers/README.md) use the static `google-ads` Dex Web connection.

In version 0.2.0, custom operation bindings must also implement campaign list, lookup, creation, status update, and removal. Applications using the built-in client get these bindings automatically.

Run `npm ci` and `npm run check` from this directory. Live Ads authorization and Dex Web field rendering have not been verified.
