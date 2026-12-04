# Braintree TypeScript connector

Read transactions, disputes, customers, payment methods, and refunds by GraphQL ID. Search transactions by ID or merchant order ID and disputes by ID or status. Go-recorded conformance checks exact requests, branches, retries, and outputs. Configure `publicKey` and secret `privateKey` using the [connection guide](../README.md). See the [runnable Dex Flow](examples/transaction-read/README.md). The package also supports charge, capture, void, refund, absolute customer updates, and deletion of customers, vaulted payment methods, and dispute evidence. Live provider authorization and financial outcomes remain unverified.

In v0.2.0, custom connections must provide all declared operations. Connections created from a Braintree client or a Dex project bind them automatically.
