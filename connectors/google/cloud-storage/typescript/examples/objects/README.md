# Bucket and object Flows (TypeScript)

This runnable Flow lists one Cloud Storage bucket page through the static `google-cloud-storage` connection. Configure OAuth as described in the [connector guide](../../../README.md). Set `GOOGLE_STORAGE_BUCKET` to a bucket name and run `npm run example:worker` in one terminal, then `npm run example:start` in another. The Flow stores the returned page in its declared Attribute and completes with the same page.

The same Worker registers the seven Flows in [operations.ts](operations.ts) for listing, reading, creating, labeling, and deleting buckets, updating object metadata, and deleting objects. Each returns the successful provider result. Inspect the bucket creation graph from the package directory with `dexcli visualize examples/objects/operations.ts --flow CloudStorageCreateBucketTypeScript --schema-version 2.0 --lint app --json --out /tmp/google-cloud-storage-typescript-create-bucket-fdg --open=false`.

With `dexcli dev` running, `npm run test:integration` exercises this Flow through a real Dex Worker and Client against a local provider fixture. The integration test lets Dex retry a bucket create whose response failed and verifies that the retry confirms the marker by reading back the bucket after a single create request. Live Google authorization and API behavior have not been verified.
