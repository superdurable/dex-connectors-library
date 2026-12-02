# Cloud Firestore connector for TypeScript

Use typed Step factories for all eight Firestore operations. The [connector guide](../README.md) describes OAuth setup, REST Value JSON, and create retry behavior. Applications supplying custom operations through `newConnectionWithOperations` must bind all eight.

The [runnable examples](examples/documents/README.md) use the static `google-firestore` connection. Run `npm ci` and then `npm run check` from this directory. The tests replay Go-recorded provider attempts. Live Google OAuth and Firestore API calls remain unverified.
