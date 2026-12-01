# Google Search Console for Dex TypeScript

This package implements the `listSites`, `getSite`, `querySearchAnalytics`, and `inspectURL` queries with a renewable OAuth connection and bounded provider requests. The queries return property permissions, search performance rows, and URL inspection results. See the [connector guide](../README.md) for Google Cloud app setup.

The runnable [sites Flow](examples/sites/README.md) uses the static `google-search-console` Dex Web connection. From this package run `npm ci` and `npm run check`. Go-recorded provider scenarios replay in `test/conformance.test.ts`. The real Dex integration test uses a local provider fixture and synthetic token; live Google authorization remains unverified.
