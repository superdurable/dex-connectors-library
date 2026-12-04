# Adobe Acrobat Sign TypeScript connector

This package reads and lists agreements, sets their visibility, creates
participant reminders, and cancels active agreements. The connector validates
and caches the regional API access point for the integration key.
Go-recorded conformance checks all five operations.

Create an integration key with `agreement_read` scope and add `agreement_write` for mutations. Save it in the Dex Web connection's secret `integration_key` field. See the [connection guide](../README.md) and [runnable example](examples/agreement-inspection/README.md). Live Adobe authorization and agreement operations remain unverified.

Custom `newConnectionWithOperations` bindings implement all five operations.
The package mock supplies scripted defaults.
