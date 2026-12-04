# LinkedIn Ads connector for TypeScript

Use typed Step factories for all eight LinkedIn Ads queries. The [connector guide](../README.md) describes OAuth setup, paging, status filters, and resource IDs. Applications supplying custom connection bindings through `newConnectionWithOperations` must supply all eight queries.

The [runnable examples](examples/accounts/README.md) use the static `linkedin-ads` connection. Run `npm ci` followed by `npm run check` from this directory. Tests replay Go-recorded provider scenarios. Live LinkedIn OAuth and API behavior remain unverified.
