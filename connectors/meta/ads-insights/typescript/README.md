# Meta Ads Insights TypeScript connector

The package reads ad metadata, lists ads, ad sets, and campaigns, and reads performance metrics through the static Dex `meta-ads-insights` connection. Results include an opaque cursor for the next page when Meta provides one. Impressions, clicks, and spend preserve Meta's original decimal text. Go-recorded scenarios verify all five queries. [Connector setup](../README.md) · [Runnable TypeScript Flows](examples/ad-inspection/README.md)
