# Box connector for TypeScript

The package implements all 17 Box operations for file and folder metadata, search, sharing, creation, copying, deletion, and bounded uploads and downloads. The [connector README](../README.md) documents the OAuth setup, size limits, and provider behavior.

`downloadFile` returns bounded Base64 content. `uploadFile` replaces an existing file by numeric ID, skips identical content, and reads back ambiguous outcomes, retrying when read-back cannot confirm the content. The [file-download example](examples/file-download/README.md) contains a runnable Worker and typed Flow.

Run `npm ci --prefix connectors/box/typescript` and `npm run check --prefix connectors/box/typescript` from the repository root. Provider behavior is replayed from `conformance/connectors/box/scenarios.json`. Live Box authorization remains unverified.

The [example Worker](examples/file-download/README.md) registers the management Flows with the static `box` connection. Custom connections built with `newConnectionWithOperations` now supply the complete operation set.
File sizes and page counts use `SignedInteger` to preserve values beyond the safe JavaScript number range. Use `exactIntegerJSONCodec` for Flow values that contain those counts.
