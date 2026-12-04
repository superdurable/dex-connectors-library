# Excel approval decision

This Flow reads a policy table and summary range, writes a literal summary row, and appends a decision row by `RequestId` once. It uses the static Dex connection name `approvals`.

Configure the Microsoft Excel OAuth connection in Dex Web using the connector's authorization guide. Choose a workbook with `ApprovalPolicy` and `Decisions` tables, a `Summary` worksheet, and a two-cell summary range such as `A1:B1`. Run `dexcli dev` and start the worker with `python -m examples.approval_decision.worker` from `python/`, setting `DEX_FLOW_SERVICE_ADDRESS` to the dev server's address. The checked-in integration test uses inert credentials and a provider stand-in with a real Dex Worker and Client.

The Worker also registers [five workbook discovery and creation Flows](discovery.py). List workbooks by drive ID, passing the returned page token to continue. List worksheets or table columns by their workbook and resource IDs. Find a table row by an exact column name and a typed cell value. Create a worksheet by workbook and a unique worksheet name. The integration test exercises all five using a local Graph stand-in.

From the package directory, generate the worksheet creation graph with `dexcli visualize examples/approval_decision/discovery.py --flow ExcelCreateWorksheetPython --python .venv/bin/python --schema-version 2.0 --lint app --json --out - --open=false`.
