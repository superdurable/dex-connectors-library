# Dropbox connector for TypeScript

This package implements all ten Dropbox operations, including name search, folder creation, deletion, copy, and move with the Go-verified request and branch contracts. See the [connector README](../README.md) for Dropbox OAuth setup, scopes, and response limits.

Use `newProjectConnection(project, "dropbox")` with operation-specific Step factories. The [file examples](examples/file-lookup/README.md) use a runnable Dex Worker. `downloadFile` returns bounded Base64 content. `uploadFile` accepts Base64 content, overwrites one path with the same bytes on retry, and returns only the provider file identity.

From the repository root, run `npm ci --prefix connectors/dropbox/typescript` and `npm run check --prefix connectors/dropbox/typescript`. The conformance test replays `conformance/connectors/dropbox/scenarios.json`; live Dropbox authorization remains unverified.

Custom operation bindings upgrading to version 0.3.0 must supply all ten operations. The built-in client binds them automatically.
