# Klaviyo connector for TypeScript

Install with `npm install @superdurable/connector-klaviyo@0.2.0`. This package implements `getProfile`, `listProfiles`, and `createEvent` with generated operation-specific Step factories and the Go connector's branches.

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `getProfile` | `newGetProfileStep` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `createEvent` | `newCreateEventStep` | `accepted` | `providerRejected`, `defect` |
| `listProfiles` | `newListProfilesStep` | `listed` | `providerRejected`, `invalidResponse`, `defect` |

`createEvent` hashes Dex's stable call ID into the Klaviyo `unique_id`; retries use the same ID. HTTP 202 confirms acceptance for asynchronous processing. All three operations retry transport failures, 408, 409, 429, and 5xx; `createEvent` also retries every status other than 202 and a definite refusal (400, 401, 403, 404, 411, 413, 414, 415, 422). Missing, invalid, or malformed stored credentials select `defect`; 401 and 403 select `providerRejected`.

`getProfile` treats the profile ID as an opaque URL path segment. It percent-encodes punctuation such as commas, semicolons, and exclamation marks before sending the request.

Create the private API key through the [connector authorization guide](../README.md#authorization). The key is resolved on each attempt and sent only in the `Authorization` header.

The [runnable profile event example](examples/profile-event/README.md) binds the static `klaviyo-profile-events` connection. Run `npm run check` for package tests, type checking, and lint; run `npm run test:integration` against a local Dex CLI dev server. The Go-recorded provider scenarios replay through this package's conformance test.

## Profile directory

The [profile directory Flow](examples/profile-directory/flow.ts) reads a single page through the named `klaviyo` connection with `profiles:read` access. Set the page size to 1–100 or use zero for 20. A blank email includes all visible profiles. Pass the returned cursor into the next request until it is empty. The Flow stores profile IDs, available email addresses, and the cursor.

From this package directory, run `npm run example:directory` with the configured project and a running Dex service. In a second terminal, run `npm run example:directory:start`. Generate the FDG 2.0 graph after building the package.

```sh
dexcli visualize examples/profile-directory/flow.ts --typescript-compiler node_modules/typescript --language typescript --schema-version 2.0 --lint app --open=false --json --out /tmp/klaviyo-profiles-typescript
```
