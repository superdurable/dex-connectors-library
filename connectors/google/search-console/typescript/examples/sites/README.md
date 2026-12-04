# Google Search Console sites Flow (TypeScript)

This runnable Dex Flow lists accessible property URLs and permissions using the static `google-search-console` connection. Configure Google OAuth with the [connector guide](../../../README.md).

From this package run `npm ci` and `npm run check`. For local FDG generation, link the unreleased package with `mkdir -p node_modules/@superdurable && ln -s ../.. node_modules/@superdurable/connector-google-search-console`, then run `dexcli visualize examples/sites/flow.ts --schema-version 2.0 --lint app --json --out /tmp/search-console-typescript-fdg --open=false`.

With `dexcli dev` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `npm run test:integration` to verify a 503 retry through a real Worker and Client. With a Google OAuth connection saved in Dex Web, run `npm run example:worker` and `npm run example:start` to list real properties. Live Google authorization remains unverified.

The same Worker registers [getSite](getSite.ts) for one property, [querySearchAnalytics](querySearchAnalytics.ts) for performance data over a date range, and [inspectURL](inspectURL.ts) for the index status of a URL within a property. Each source can be passed to the same FDG command. The integration suite runs these three Flows against recorded Google responses.

[ListSitemaps](listSitemaps.ts) accepts a property URL and optional sitemap index. [GetSitemap](getSitemap.ts) accepts a property URL and sitemap URL. Both Flows use the exact integer codec for the receiving Step and result Attribute. Read their outputs with `result.singleOutput(exactIntegerJSONCodec())` to preserve large counts.
