# Recurly connector for TypeScript

Install `@superdurable/connector-recurly@0.2.0`. The package requires
`@superdurable/connectors-sdk@0.12.0` and `@superdurable/dex>=1.28.0`.

| Resource | Step factories |
| --- | --- |
| Account | `newListAccountsStep`, `newGetAccountStep`, `newCreateAccountStep`, `newSetAccountTimeZoneStep`, `newReactivateAccountStep` |
| Invoice | `newListInvoicesStep`, `newGetInvoiceStep` |
| Plan | `newListPlansStep`, `newGetPlanStep`, `newCreatePlanStep`, `newRenamePlanStep`, `newDeletePlanStep` |
| Subscription | `newListSubscriptionsStep`, `newGetSubscriptionStep`, `newCancelSubscriptionStep`, `newReactivateSubscriptionStep` |

Creates use call-derived codes and confirm duplicate responses by reading
the same code. Lifecycle actions can confirm the resulting state by reading
the resource. See the [operation contract](../README.md). The plan interval length preserves signed 64-bit integers. Use
`parseExactIntegerJSON` and `exactIntegerJSONCodec` to carry integers
outside the JavaScript safe range.

Supply all 16 bindings if you call `newConnectionWithOperations` directly.
Generated mocks supply manifest defaults.

Configure the private `recurly` connection in [Dex Web](../README.md#connect)
and run the [example Worker](examples/account-inspection/README.md).

Run `npm ci && npm run check` for Go-recorded conformance and package checks.
Set `DEX_FLOW_SERVICE_ADDRESS` to the gRPC address of a running `dexcli dev` and
run `npm run test:integration` for real Dex integration with synthetic Recurly
responses.
