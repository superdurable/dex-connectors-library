# Insightly TypeScript connector

This package implements all eight [Insightly operations](../README.md). The two contact identity queries return IDs, names, and email addresses. The six record operations preserve provider field names and values. Go-recorded conformance scenarios verify the requests, outputs, retry decisions, and bounded create checkpoints.

In 0.3.0, custom connection bindings must implement the six added operations. The package connection factory supplies them automatically.

Sign in to [Insightly CRM](https://login.insightly.com/), open the top-right user icon > **User Settings > User Settings > API**, and copy your personal API key into Dex secret `api_key`. Copy the pod-specific v3.1 API URL into `baseUrl` if it differs from the displayed na1 default. See the [connector README](../README.md) and [contact discovery example](examples/contact-discovery/README.md).

JavaScript numbers cannot represent provider numeric IDs above the safe integer limit exactly; the connector rejects such inputs and does not confirm write responses with an unrepresentable ID. Live Insightly authorization and responses have not been verified locally. Package release is independent of the Go and Python releases.
