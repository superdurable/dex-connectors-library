# Lucid TypeScript connector

Use `listDocuments` to list one page, `searchDocuments` to match keywords, and `getDocument` to read one document's metadata by UUID. Both page queries return IDs, titles, and the next opaque page token. The lookup returns ID, title, product, version, page count, and edit permission. A missing document selects `notFound`. The version and page count must fit in JavaScript safe integers.

Create a personal API key in [Lucid Developer Portal > API Keys](https://lucid.app/developer) with `DocumentReadonly` grant and enter it in Dex Web secret `api_key`. Leave `baseUrl` blank for the public API endpoint. See the [connector README](../README.md) and [runnable example](examples/document-discovery/README.md). Real Lucid authorization remains unverified.
