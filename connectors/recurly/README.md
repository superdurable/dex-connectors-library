# Recurly connector

The Go, Python, and TypeScript connectors implement all 16 operations. The `getAccount` Query reads one Recurly account's ID and stable code. Contact, billing, and payment details are excluded from Dex Results.

`listAccounts` reads a bounded page of 1 to 200 account identities from [Recurly's account list](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/list_accounts); its `hasMore` value indicates another page. `createAccount` uses the [account creation API](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/create_account) and takes a 1 to 12 character `codePrefix` containing letters, digits, `_`, or `-`. It appends a Dex Call marker to form a unique account code, then confirms any duplicate-code response by reading that exact code. The result contains only ID and code.

`setAccountTimeZone` replaces an account's `preferred_time_zone` with a valid IANA name through [Update Account](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/update_account). `reactivateAccount` uses [Reactivate Account](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/reactivate_account) and confirms a repeated `422` response by reading the account's active state. Reactivation does not restore deleted billing information.

`listSubscriptions` and `getSubscription` return only subscription ID and lifecycle state from the [Subscriptions API](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/list_subscriptions). The list takes a page `limit` from 1 to 200 and reports `hasMore`; the lookup takes a subscription ID. `cancelSubscription` cancels at the end of the current term, and `reactivateSubscription` restores a canceled subscription before expiration. Both use [Recurly's lifecycle endpoints](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/cancel_subscription), retry unknown outcomes, and confirm repeated `422` responses by reading the current state. A future subscription may become `failed` when canceled and cannot be reactivated.

`listPlans`, `getPlan`, `createPlan`, `renamePlan`, and `deletePlan` use the [Plans API](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/list_plans). Lists use a `limit` from 1 to 200 and report `hasMore`; lookups, renames, and deletes take a plan ID or `code-` prefixed code. Creation takes a lowercase code prefix, subscriber-facing name, uppercase currency code, major-unit price, and billing interval (`days` or `months` plus a positive length). The connector appends the Dex Call marker to form a unique plan code and confirms duplicate codes by reading back that code. Rename replaces the plan name; delete is idempotent when the plan is already absent. Plan results contain only ID, code, and name.

`listInvoices` and `getInvoice` read only invoice ID and state through the [Invoices API](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/list_invoices). The list takes a page `limit` from 1 to 200 and reports `hasMore`; lookup takes an invoice ID. Billing amounts, account contact data, and payment details are excluded. Invoice creation, collection, refund, and email actions are deferred because they may charge, refund, or notify a customer more than once after an unknown outcome.

## Connect

Sign in to the [Recurly admin console](https://app.recurly.com) with Integration permission. Open **Integrations > API Credentials**, scroll to **Add Private API Key**, name the integration, and save. Copy the complete unencoded secret key into Dex Web `api_key`. Recurly Private API Keys grant full account access. Revoke or regenerate a key under **Developers > API Keys**. The connector uses HTTP Basic with the key as username and an empty password. See [Recurly's REST API key guide](https://docs.recurly.com/recurly-subscriptions/docs/api-keys).

Leave `baseUrl`, `timeout`, and `maxResponseBytes` blank for their displayed defaults. `baseUrl` is the fixed `https://v3.recurly.com` root. Find the account's non-secret ID in account details or a Recurly API response and pass it as `accountId`. To query by account code, prefix it with `code-`, such as `code-acme`; blank is invalid. Account IDs and codes each have at most 50 characters. Every request pins `Accept: application/vnd.recurly.v2021-02-25+json`. See [the account endpoint](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/get_account) and [versioning guide](https://docs.recurly.com/recurly-subscriptions/v2021-02-25/reference/getting-started-v2021-02-25).

## Examples and verification

Use the static `recurly` connection to run the [Go examples](go/examples/account-inspection/README.md),
[Python examples](python/examples/account_inspection/README.md), or
[TypeScript examples](typescript/examples/account-inspection/README.md).
Go-recorded conformance checks exact requests, branches, retries, and outputs
across all three languages. The example integration tests run on real Dex
with synthetic responses. Recurly key setup, site configuration, and actual
provider reads and writes still need a user-controlled Recurly account.
