# Google Analytics 4 property Flow (Python)

This runnable Dex Flow reads one Analytics 4 property and persists its name, time zone, and currency. Configure the static `google-analytics-4` OAuth connection using the [connector guide](../../../README.md).

From this package, run `uv sync --group dev`. Generate its FDG with `dexcli visualize examples/property/flow.py --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/analytics4-python-fdg --open=false`. With `dexcli dev` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/property/integration_test.py` to check a 503 retry through a real Dex Worker and Client with a synthetic token. For a real account, run `uv run python -m examples.property.worker`; live Google authorization remains unverified.

The Worker also registers the property and data stream listing Flows. Start `GoogleAnalytics4PropertiesPython` or `GoogleAnalytics4DataStreamsPython` with an account ID or property ID respectively. Each Flow returns one page. Pass the returned page token on the next run to continue.

Start `GoogleAnalytics4RealtimeReportPython` with a numeric GA4 property ID and at least one realtime metric. Omitting the minute range reads the current minute and the preceding 29 minutes. The default row limit is 100.
