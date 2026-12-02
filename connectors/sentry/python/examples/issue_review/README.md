# Sentry issue review Worker

Run `uv run python -m examples.issue_review.worker` from the Python package with the static `sentry` connection configured in Dex Web.

## Management Flows

[operations.py](operations.py) defines one runnable Flow for each management
operation. The same Worker registers these Flows on the named connection.
Run the integration test from the Python package directory with
`dexcli dev -open=false` running.

```sh
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest -q examples/issue_review/management_integration_test.py
dexcli visualize examples/issue_review/operations.py --flow SentryListTeamsPython --schema-version 2.0 --lint app --python .venv/bin/python --open=false
```
