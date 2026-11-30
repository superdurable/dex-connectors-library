# Web Feeds for Python

Read public RSS, RDF, Atom, JSON Feed, sitemap, HTML and plain-text documents from a Dex Flow. The package exposes Query Steps for all five connector operations.

| Step factory | Result |
| --- | --- |
| `new_read_feed_step` | Feed entries with bounded summaries, dates and stable item IDs |
| `new_discover_feeds_step` | Feed links advertised by an HTML page |
| `new_read_sitemap_step` | Filtered page entries or child sitemaps |
| `new_read_page_metadata_step` | Canonical URL, Open Graph fields and structured article dates |
| `new_read_page_step` | Readable article or plain text |

The client accepts public HTTP and HTTPS document URLs, upgrades HTTP to HTTPS and checks every redirect and resolved address. It requires no credentials. Feed, sitemap and page reads accept validators from an earlier result. The `notModified` branch returns the updated validators. HTTP 429 and transient server failures request a Dex retry.

Install this checkout with `uv sync`. The [runnable read-feed example](examples/read_feed/README.md) registers the static `web-feed-public` connection, executes the provider Query and persists its typed feed result. The [connector README](../README.md) documents the request limits, output bounds and branches.

Run `uv run pytest` for the Go-recorded HTTP scenarios and parser tests.
