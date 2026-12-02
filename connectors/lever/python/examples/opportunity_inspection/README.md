# Lever Python opportunity inspection

This runnable Flow calls `getOpportunity` through the static `lever` connection, persists the selected opportunity stage, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/lever/python`, run `uv run python -m examples.opportunity_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `LeverOpportunityInspectionPython` with a unique Flow ID and input `{"opportunityId":"250d8f03-738a-4bba-a671-8a3d73477145"}`. Replace the sample opportunity ID with one returned by Lever.

The same Worker registers read Flows for opportunity lists, postings, notes,
interviews, and users. Use the `Lever<Operation>Python` Flow type and the
corresponding typed JSON input. For example, start `LeverListPostingsPython`
with `{"state":"draft"}`. See the runnable [read Flows](operations.py) for the full
list of Flow types and input models.

The Worker also registers [write Flows](write_flows.py) for all 15 mutations. For
example, run the stage update with the opportunity UID and destination stage
UID from your Lever account. The Step reads the current stage first and
confirms that Lever reports the requested stage. Create Flows use the
connector’s configured send cap and fail the Flow if the result remains
uncertain at that cap.
