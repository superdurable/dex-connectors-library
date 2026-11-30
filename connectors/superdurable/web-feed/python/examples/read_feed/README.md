# Read a public feed

This Flow reads a feed URL supplied at startup and returns the typed feed with at most the requested number of entries. Its Worker loads the `web-feed-public` Web Feeds connection from the Dex project. Create that connection in Dex Web Connections using the default configuration. No provider credential is required.

From the Python package directory, run the following commands to generate and lint its Flow Definition Graph.

```sh
uv sync
uv run dexcli visualize examples/read_feed/flow.py --language python --python "$PWD/.venv/bin/python" --schema-version 2.0 --lint app --json --open=false --out /tmp/web-feed-python
```

With a running Dex server and the Worker project environment configured, start the Worker with `uv run python -m examples.read_feed.worker`. Start `WebFeedReadFeed` with `{"url":"https://go.dev/blog/feed.atom","limit":2}`.

For deterministic integration testing, start `dexcli dev -open=false` and run the test against its Flow service.

```sh
DEX_FLOW_SERVICE_ADDRESS=localhost:8801 uv run pytest examples/read_feed/integration_test.py
```

The test serves a 503 and then an RSS document through an in-memory HTTP transport. It checks the two fetch attempts and the feed returned across the Worker and Client boundary.
