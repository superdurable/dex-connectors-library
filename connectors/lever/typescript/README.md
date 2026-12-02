# Lever TypeScript connector

Read and manage Lever opportunities, postings, notes, interviews, and users through 25 operation-specific Step factories. Creation uses a durable send cap. Absolute replacements, deletes, and activation changes are safe to repeat. Go-recorded conformance checks exact requests, branches, retries, and outputs. Use the generated `exactIntegerJSONCodec` to preserve signed 64-bit values in note and interview results.

Create a Lever API key under **Settings > Integrations and API > API Credentials** and save it as `api_key` in Dex Web Connections. Leave `baseUrl` blank for the default endpoint. See the [connection guide](../README.md) and [runnable example](examples/opportunity-inspection/README.md). Live provider authorization remains unverified.

In v0.2.0, custom connections must provide each declared operation. Connections created from a Lever client or a Dex project supply these operations automatically.
