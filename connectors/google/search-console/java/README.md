# Google Search Console for Dex Java

The [Worker](examples/io/superdurable/dexconnectors/googlesearchconsole/SearchConsoleWorker.java) registers six read-only Flows on the static `google-search-console` Dex Web connection. Configure the provider application and authorize it with the [connector setup guide](../README.md).

| Flow | Input | Result |
| --- | --- | --- |
| JavaGoogleSearchConsoleListSites | Empty object | Properties visible to the account and their permission levels |
| JavaGoogleSearchConsoleGetSite | Property identifier | Permission level for that property |
| JavaGoogleSearchConsoleQuerySearchAnalytics | Property, inclusive dates, optional dimensions, search type and pagination | Grouped search performance metrics |
| JavaGoogleSearchConsoleListSitemaps | Property and optional sitemap index | Submitted sitemaps and their processing status |
| JavaGoogleSearchConsoleGetSitemap | Property and full sitemap URL | Submission metadata and integer error and warning counts |
| JavaGoogleSearchConsoleInspectURL | Property, page URL and optional language code | Indexed status from the URL Inspection API |

Launch the Worker from this directory with the Dex project environment configured. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex server.

```sh
./gradlew --include-build ../../../../sdkjava searchConsoleWorker
```

Run `./gradlew --include-build ../../../../sdkjava build dexDevTest` against a local Dex server to build the package, replay Go provider scenarios and Google OAuth refresh cases, and verify each Flow with a loopback provider. The Worker tests exercise a 503 retry, both configured API origins, and 64-bit sitemap counts.

Generate a Flow Definition Graph from any of the six Flow source files.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/googlesearchconsole/GetSiteFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/search-console-java-get-site
```

Dex CLI 1.48.1 leaves imported Java input and Query Step types unresolved and omits the success edge in these static graphs. The Worker integration test verifies the transition to each completion Step.
