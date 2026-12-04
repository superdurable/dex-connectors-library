# Adobe Acrobat Sign Python connector

This package reads and lists agreements, sets their visibility, creates
participant reminders, and cancels active agreements. The connector validates
and caches the regional API access point for the integration key.
Go-recorded conformance checks all five operations.

Create an integration key with `agreement_read` scope and add `agreement_write` for mutations. Save it in the Dex Web connection's secret `integration_key` field. See the [connection guide](../README.md) and [runnable example](examples/agreement_inspection/README.md). Live Adobe authorization and agreement operations remain unverified.

Custom `new_connection_with_operations` bindings take all five operations
as keyword arguments. `adobe_acrobat_signmock.Mock` supplies scripted defaults.
