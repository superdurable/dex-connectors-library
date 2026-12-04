# Insightly Python connector

This package implements all eight [Insightly operations](../README.md). The two contact identity queries return IDs, names, and email addresses. The six record operations preserve provider field names and values. Go-recorded conformance scenarios verify the requests, outputs, retry decisions, and bounded create checkpoints.

In 0.3.0, custom connection bindings must implement the six added operations. The package connection factory supplies them automatically.

Sign in to [Insightly CRM](https://login.insightly.com/), open the top-right user icon > **User Settings > User Settings > API**, and copy your personal API key into the Dex secret `api_key`. Copy the pod-specific v3.1 API URL into `baseUrl` if it differs from the displayed na1 default. See the [connector README](../README.md) and [runnable example](examples/contact_discovery/README.md). Live provider authorization remains unverified.
