# Amplitude TypeScript connector

Use `searchUsers`, `getUserActivity`, `queryChart`, and `getActiveUserCounts` for Dashboard queries. Use `trackEvent`, `identifyUser`, and `unsetUserProperty` for event ingestion and user property updates. The manifest generates typed Step factories for all seven operations. Applications supplying custom operations must bind all seven through `newConnectionWithOperations`.

Configure the project API key and secret key using the [connection guide](../README.md). The [runnable Dex examples](examples/user-search/README.md) exercise every operation against fixture responses on a local Dex stack. Live Amplitude authorization and API responses remain unverified.
