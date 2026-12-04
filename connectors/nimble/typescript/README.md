# Nimble TypeScript connector

Version 0.2.0 implements all 11 Nimble operations for Dex TypeScript Flows.
The [connector guide](../README.md) describes the contact reads, mutations,
note operations, branches, and retry rules. The
[runnable Worker](examples/contact-id-discovery/README.md) registers search and the contact and note
lifecycle examples with the same `nimble` connection.

If you supply custom handlers with `newConnectionWithOperations`, pass handlers for the nine
added operations when upgrading to 0.2.0. The client-backed constructor and
project connection bind them automatically.


Sign in to [Nimble CRM](https://app.nimble.com/) as an administrator, open **Settings > API Token > Generate New Token**, name the token and choose Contacts scope, then copy it into Dex secret `api_key`. An administrator may need to grant API access under **Settings > Users**. See the [connector README](../README.md) and [contact ID discovery example](examples/contact-id-discovery/README.md).

Live Nimble authorization and responses have not been verified locally. Package release is independent of the Go and Python releases.

Run `npm run check` to replay Go-recorded requests, responses, and checkpoints.
Set `DEX_FLOW_SERVICE_ADDRESS` to a local Dex server and run
`npm run test:integration` to verify the example Flows against a Nimble fixture.
