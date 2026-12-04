# Zendesk Sell TypeScript connector

This package implements all ten Zendesk Sell operations for Dex TypeScript Flows. Use the lead operations for lead discovery and writes. Use the record operations with contacts, deals, tasks, and notes. The provider requests, typed outputs, branches, and retries replay against the Go reference. The custom connection constructor `newConnectionWithOperations` requires handlers for all ten operations in version 0.2.0.

Sign in to [Zendesk Sell](https://app.futuresimple.com/) with account management privileges and open Integrations > OAuth > Access Tokens. Add a User Token, then copy its one-time secret into Dex `access_token`. The API root defaults to `https://api.getbase.com/v2`; leave `baseUrl` blank unless using a sanctioned proxy. See the [connector README](../README.md) and [runnable example](examples/lead-discovery/README.md). Live provider authorization remains unverified.

JavaScript numbers cannot represent provider numeric IDs above the safe integer limit exactly; queries select `invalidResponse` for those responses, and writes retry an unconfirmed result. The TypeScript package releases independently of the Go and Python packages.
