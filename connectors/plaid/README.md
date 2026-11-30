# Plaid connector

The Go, Python, TypeScript, Java, and Rust `getAccounts` Query returns account IDs, types, and subtypes for one linked Plaid Item. All five languages provide `getItem` to read the Item ID, institution ID, and enabled products, plus `removeItem` to disconnect that Item. Names, masks, balances, and credentials stay out of Dex Results. Plaid's `ITEM_NOT_FOUND` error for a removed or unknown Item selects `notFound` for reads; removal treats it as an already disconnected Item. Other Plaid errors, including `INVALID_ACCESS_TOKEN`, select `providerRejected`.

## Connect

Sign in to the [Plaid Dashboard](https://dashboard.plaid.com), open **Build > Keys**, and copy the client ID and the secret for the selected environment into Dex Web `client_id` and `secret`. Link one Item through Plaid Link, exchange its public token with `POST /item/public_token/exchange`, then store the returned access token in secret `access_token`. One Dex connection binds one Item token. Pass the non-secret Item ID returned by the exchange as Flow input `itemId`. See [Plaid API overview](https://plaid.com/docs/api/) and [Accounts API](https://plaid.com/docs/api/accounts/).

Leave `baseUrl` blank for Sandbox at `https://sandbox.plaid.com`, or use `https://production.plaid.com` for Production. Match the environment of the secret and Item token. `timeout` is a per-request Go duration and `maxResponseBytes` is a byte limit; blank uses the displayed defaults. Plaid's `/accounts/get` returns cached account information; this connector exposes no balances.

## Examples and verification

Run the [Go](go/examples/accounts-inspection/README.md), [Python](python/examples/accounts_inspection/README.md), or [TypeScript](typescript/examples/accounts-inspection/README.md) Flow with the static `plaid` connection. The Go example reads the Item after the accounts. The Python and TypeScript Workers expose separate Item inspection and disconnection Flows. Run disconnection only for explicit offboarding, as it invalidates the connection’s access token. Go-recorded conformance checks requests, branches, retries, and outputs; the Python, TypeScript, Java, and Rust packages replay all three operations. Local integration tests exercise real Dex with fixture providers. The conformance suite checks repeated response fields, including conflicting or mistyped removal confirmations. An invalid confirmation retries until Plaid confirms removal or reports the Item absent. Real Plaid authorization, account retrieval, and removal remain unverified.

The [Java Worker](java/README.md) registers all three operations as independent Flows. The [Rust examples](rust/README.md) provide a separate Worker for each operation. Both resolve the Item credentials for every request.
