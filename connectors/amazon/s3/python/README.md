# Amazon S3 Python connector

`dex-connector-amazon-s3` provides all 13 S3 operations for Dex Flows, including bucket and folder management, binary reads, copying, and deletion. The generated Step factories and project connection bind the static `amazon-s3-report-archive` connection. See [the connector authorization guide](../README.md#authentication) for IAM, R2, and MinIO setup.

The [report archive example](examples/report_archive/README.md) uses the four report archive operations and registers the management Flows with the same Worker. Go-recorded scenarios cover provider outcomes, retries, binary reads, and copy confirmation. Live Amazon S3, R2, and MinIO authorization and object behavior have not been verified for this Python package.

Start `dexcli dev` on unused local ports and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex Server address. From `connectors/amazon/s3/python`, run `uv run python -m examples.report_archive.main`. In another terminal in that directory, run `uv run python -m examples.report_archive.start <unique-flow-id> examples/report_archive/input.example.json` to start a report.
