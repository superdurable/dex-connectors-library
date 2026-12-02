# Drip TypeScript connector

Install `@superdurable/connector-drip@0.2.0`. The package requires
`@superdurable/connectors-sdk@0.12.0` and `@superdurable/dex>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Account | `newListAccountsStep` |
| Campaign | `newListCampaignsStep`, `newGetCampaignStep`, `newActivateCampaignStep`, `newPauseCampaignStep` |
| Subscriber | `newGetSubscriberStep`, `newListSubscribersStep`, `newUpsertSubscriberStep`, `newDeleteSubscriberStep` |
| Campaign membership | `newListCampaignSubscribersStep`, `newListSubscriberCampaignSubscriptionsStep`, `newSubscribeToCampaignStep`, `newRemoveSubscriberFromCampaignStep`, `newUnsubscribeSubscriberFromAllStep` |

Use `maxSends` to override the subscription Step's send cap. An unconfirmed
capped attempt selects `uncertain`. Page numbers and counts preserve signed
64-bit integers. Use `parseExactIntegerJSON` and `exactIntegerJSONCodec` to
carry values outside the JavaScript safe range. See the
[operation contract](../README.md).
If you call `newConnectionWithOperations` directly, supply all 14 operation
bindings. Generated mocks supply manifest defaults.

Configure the private `drip` connection and run the
[example Worker](examples/account-discovery/README.md). Run `npm ci && npm run check`
for package checks and Go-recorded provider conformance. Set
`DEX_FLOW_SERVICE_ADDRESS` to the gRPC address of a running `dexcli dev` and run
`npm run test:integration` for real Dex integration with synthetic Drip responses.
