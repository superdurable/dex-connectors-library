# Google Search Console for Dex TypeScript

This package implements the `listSites`, `getSite`, `querySearchAnalytics`, `inspectURL`, `listSitemaps`, and `getSitemap` queries with a renewable OAuth connection and bounded provider requests. The queries return property permissions, search performance rows, URL inspection results, and sitemap processing metadata. Sitemap counts preserve signed 64-bit integer precision through the exported `exactIntegerJSONCodec`. See the [connector guide](../README.md) for Google Cloud app setup.

The runnable [sites Flow](examples/sites/README.md) uses the static `google-search-console` Dex Web connection. From this package run `npm ci` and `npm run check`. Go-recorded provider scenarios replay in `test/conformance.test.ts`. The real Dex integration test uses a local provider fixture and synthetic token; live Google authorization remains unverified.
