# Razorpay Python connector

Version 0.2.0 supports all 13 Razorpay connector operations for payments, orders, refunds, and standard payment links. Go-recorded conformance checks exact requests, branches, retries, and outputs.

Create a Razorpay Test or Live key pair under **Account & Settings > API Keys**, then save its Key ID and Key Secret as `key_id` and `key_secret` in Dex Web Connections. Leave `baseUrl` blank for the default endpoint. See the [connection guide](../README.md) and [runnable example](examples/payment_inspection/README.md). Live provider authorization remains unverified.

Custom connections using `new_connection_with_operations` must bind the 12 added operation handlers. Local Dex integration covers all 12 new Flows with a stand-in provider. It checks that an order receipt survives a 503 and a refund idempotency key survives a 409. Live Razorpay API calls remain unverified.
