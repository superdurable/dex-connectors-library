# Braintree TypeScript connector

Read transactions, disputes, customers, payment methods, and refunds by GraphQL ID. Search transactions by ID or merchant order ID and disputes by ID or status. Go-recorded conformance checks exact requests, branches, retries, and outputs. Configure `publicKey` and secret `privateKey` using the [connection guide](../README.md). See the [runnable Dex Flow](examples/transaction-read/README.md). Live provider authorization remains unverified.

In v0.2.0, custom connections must provide all declared Queries. Connections created from a Braintree client or a Dex project bind them automatically.
