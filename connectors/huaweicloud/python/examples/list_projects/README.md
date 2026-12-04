# huaweicloud listAccessibleProjects example

`ListProjectsFlow` calls the manifest-declared `listAccessibleProjects` Query through the static `huaweicloud` connection, persists the typed result as a Dex Attribute, and completes the Flow. Optional provider failure branches are unwired and therefore fail the Flow. The integration test starts a real Dex Worker and Client using the connector's generated provider mock; `tests/test_conformance.py` separately replays exact Go-recorded HTTP requests and outcomes.

Create a `huaweicloud` connection in Dex Web using the authorization guide in `../../connector.yaml`. Its configuration fields already carry provider links, formats, blank behavior, and displayed defaults. The Query has no separate configuration UI fields.

From `connectors/huaweicloud/python`, run `uv sync --locked`; start `dexcli dev -open=false`, then run `uv run python -m examples.list_projects.worker` with the Dex project connection environment. Generate strict FDG 2.0 with:

```sh
uv run dexcli visualize examples/list_projects/flow.py --language python --schema-version 2.0 --lint app --json --out /tmp/dex-huaweicloud-python-fdg --open=false --python .venv/bin/python
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex development server and run `uv run pytest examples/list_projects/integration_test.py`. The checked-in test uses no real provider credential. Live provider authorization and calls remain unverified.

The integration tests exercise the manifest mock and a two-request IAM exchange. A project-list outage forces the Worker to obtain a fresh token on retry.
