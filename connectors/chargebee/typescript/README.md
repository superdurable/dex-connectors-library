# Chargebee TypeScript connector

TypeScript implements the eight read-only Chargebee v2 operations. Go-recorded conformance checks exact requests, branches, retries, and outputs.

Create a Read-Only API key in the Chargebee site's **Settings > Configure Chargebee > API Keys and Webhooks > API Keys** and save it as `api_key` in Dex Web Connections. Set `baseUrl` to the matching `https://{site}.chargebee.com/api/v2`. See the [connection guide](../README.md) and [runnable example](examples/subscription-inspection/README.md). Live provider authorization remains unverified.

| Resource | Query pair | Runnable Flow |
| --- | --- | --- |
| Subscription | `listSubscriptions`, `getSubscription` | [InspectSubscriptionFlow](examples/billing-catalog/subscription.ts) |
| Customer | `listCustomers`, `getCustomer` | [InspectCustomerFlow](examples/billing-catalog/customer.ts) |
| Invoice | `listInvoices`, `getInvoice` | [InspectInvoiceFlow](examples/billing-catalog/invoice.ts) |
| Event | `listEvents`, `getEvent` | [InspectEventFlow](examples/billing-catalog/event.ts) |

Each catalog Flow reads one page, looks up its first ID and returns the selected metadata. An empty page completes without a result. Omit `limit` to use the provider default, or supply 1 through 100. Pass the returned `nextOffset` unchanged as `offset` to read the next page. Each cursor may contain up to 1,000 UTF-8 bytes and cannot contain line breaks.

Invoice totals in minor currency units and event timestamps in Unix seconds use `SignedInteger`. Values within the JavaScript safe integer range are numbers. Larger values retain their signed decimal JSON token. Use the exported `exactIntegerJSONCodec` when reading these results in Steps, Attributes and clients. The [invoice Flow](examples/billing-catalog/invoice.ts) and its [Worker integration test](test/integration/billing-catalog.integration.test.ts) show both sides.

Start the configured Worker with `npm run example:worker`. Set `DEX_FLOW_SERVICE_ADDRESS` to a running headless Dex service and run `npm ci && npm run check && npm run test:integration` from the package directory. For FDG generation, copy the billing catalog examples into a consumer with this connector installed in `node_modules`, then run the following commands in that consumer.

```sh
for resource in subscription customer invoice event; do
  dexcli visualize "examples/billing-catalog/$resource.ts" --language typescript --schema-version 2.0 --lint app --open=false --json --out "/tmp/chargebee-typescript-$resource"
done
```
