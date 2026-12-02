# Square connector for Python

Install with `pip install dex-connector-square==0.2.0`. The package requires
`dex-connectors-sdk==0.13.0` and `dex-python-sdk>=1.28.0`, and provides all 17 Square Queries. See [connector contract](../README.md#operations).

## Run

Create the [Dex Web connection](../README.md#authentication-and-configuration)
named `square`. Start the Worker with `uv run python -m examples.resource_read.worker`
after `dexcli dev` loads the project. The [payment page Flow](examples/resource_read/flow.py)
and the [resource queries](examples/resource_read/reads.py) use that connection.
From the package directory, validate a resource Flow with strict FDG 2.0:

```sh
uv run dexcli visualize examples/resource_read/reads.py --flow SquareSearchCatalogObjectsPython --schema-version 2.0 --lint app --json --out - --open=false
```

Each request resolves the access token for the current attempt and sends it in
the bearer header with `Square-Version: 2026-09-16`.

## Tests

`squaremock.Mock` supplies manifest defaults and scripts individual Queries.
Use `uv run pytest tests` to replay the provider scenarios. With a local Dex dev
service, set `DEX_FLOW_SERVICE_ADDRESS` and run
`uv run pytest examples/resource_read/reads_integration_test.py`.
