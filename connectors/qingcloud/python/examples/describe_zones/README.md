# qingcloud Query example

`flow.py` defines a runnable Dex Flow with the static `qingcloud` connection. `worker.py` starts the Worker and `integration_test.py` verifies a provider 503 retry through a real Dex Worker and Client.

Start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS`, then run `uv run pytest examples/describe_zones/integration_test.py`. The provider is an inert HTTP fake; live provider authorization remains unverified.

Generate the FDG 2.0 file from the Python package directory.

```sh
uv run dexcli visualize examples/describe_zones/flow.py --language python --python "$PWD/.venv/bin/python" --schema-version 2.0 --lint app --json --open=false --out /tmp/qingcloud-python
```

The Flow starts with `{}`. The CLI reports that the imported empty start-input type cannot drive a form. The Worker accepts the empty object.
