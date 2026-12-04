# PubSub connector for TypeScript

This package implements all 13 Google Cloud Pub/Sub operations in the shared [manifest](../connector.yaml). The [runnable Flows](examples/topics/README.md) use the static `google-pubsub` Dex Web connection for topics, subscriptions, publishing, pulling, and acknowledgement. The [connector guide](../README.md) covers OAuth setup.

Run `npm ci` and `npm run check` from this directory. Live PubSub authorization and Dex Web field rendering have not been verified.
