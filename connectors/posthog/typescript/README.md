# PostHog TypeScript connector

This package implements all six operations in the [PostHog connector contract](../README.md).
The project token sends events. A personal API key with `insight:read` lists
saved insight identities. Both are resolved for each call.

Use `newCreateAliasStep`, `newIdentifyPersonStep`, `newTrackPageViewStep`,
and `newTrackScreenViewStep` for typed event Steps. See the
[runnable profile activity Flow](examples/provider-operations/README.md)
for inputs and verification commands. Run `npm run check` to check types,
lint, the build, and Go-recorded provider parity.

Pass an object with all six methods to `newConnectionWithOperations` for
custom bindings. The package mock provides defaults for all six operations.
