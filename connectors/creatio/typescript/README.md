# Creatio connector for TypeScript

Install `@superdurable/connector-creatio` 0.2.0 with `@superdurable/connectors-sdk` 0.12.0. The package implements all
25 Creatio OData operations through generated Step factories on the named
`creatio` connection. Custom connections bind the full generated operation set.

The [connector guide](../README.md) covers Identity Service setup, permissions,
and token renewal. The [example Worker](examples/contact-inspection/README.md) registers the contact,
account, activity, opportunity, and lead operations and shows how to verify
them with a local Dex server.

The suites replay Go-recorded OData requests and outcomes. Live Creatio
authorization, OData calls, and instance-specific business processes remain
unverified.
