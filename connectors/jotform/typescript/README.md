# Jotform TypeScript connector

Install with `npm install @superdurable/connector-jotform@0.3.0`. The package implements all ten [Jotform operations](../README.md). Use a read-only API key for Queries or a Full Access key for writes. [Jotform connection setup](../README.md)

The [example Worker](examples/form-inspection/README.md) uses the static connection name `jotform`. Form and submission reads return metadata. Pass only non-secret values in write inputs because Flow execution stores those inputs. Form and submission creation use a cap on possible sends and select `uncertain` when the outcome remains unconfirmed at the cap.

Custom connections passed to `newConnectionWithOperations` must provide all ten operations. Run `npm run check` for Go-recorded provider conformance. The example integration tests run against real Dex with recorded responses. Live Jotform authorization and provider behavior remain unverified.
