# Chargebee Python connector

Python implements the eight read-only Chargebee v2 operations. Go-recorded conformance checks exact requests, branches, retries, and outputs.

Create a Read-Only API key in the Chargebee site's **Settings > Configure Chargebee > API Keys and Webhooks > API Keys** and save it as `api_key` in Dex Web Connections. Set `baseUrl` to the matching `https://{site}.chargebee.com/api/v2`. See the [connection guide](../README.md) and [runnable example](examples/subscription_inspection/README.md). Live provider authorization remains unverified.

| Resource | Query pair | Runnable Flow |
| --- | --- | --- |
| Subscription | `listSubscriptions`, `getSubscription` | [InspectSubscriptionFlow](examples/billing_catalog/subscription.py) |
| Customer | `listCustomers`, `getCustomer` | [InspectCustomerFlow](examples/billing_catalog/customer.py) |
| Invoice | `listInvoices`, `getInvoice` | [InspectInvoiceFlow](examples/billing_catalog/invoice.py) |
| Event | `listEvents`, `getEvent` | [InspectEventFlow](examples/billing_catalog/event.py) |

Each catalog Flow reads one page, looks up its first ID and returns the selected metadata. An empty page completes without a result. Omit `limit` to use the provider default, or supply 1 through 100. Pass the returned `nextOffset` unchanged as `offset` to read the next page. Each cursor may contain up to 1,000 UTF-8 bytes and cannot contain line breaks.

Run all examples on the existing Worker with `uv run python -m examples.subscription_inspection.worker` after configuring the static `chargebee` project connection. With a headless Dex service running, set `DEX_FLOW_SERVICE_ADDRESS` and run the fixture-backed tests and graph generation from this package directory.

```sh
uv run pytest tests examples/billing_catalog/integration_test.py examples/subscription_inspection/integration_test.py
for resource in subscription customer invoice event; do
  uv run dexcli visualize "examples/billing_catalog/$resource.py" --language python --schema-version 2.0 --lint app --open=false --json --out "/tmp/chargebee-python-$resource"
done
```
