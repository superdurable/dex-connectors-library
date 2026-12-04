# Ashby Python candidate inspection

This runnable Flow calls `getCandidate` through the static `ashby` connection, persists the selected candidate profile, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/ashby/python`, run `uv run python -m examples.candidate_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `AshbyCandidateInspectionPython` with a unique Flow ID and input `{"candidateId":"e9ed20fd-d45f-4aad-8a00-a19bfba0083e"}`. Replace the sample candidate ID with one returned by Ashby.

The Worker registers the additional Ashby Query Flows in [reads.py](reads.py). Start the Flow type declared in that file. Where a list returns a continuation cursor, pass it to the next call with the same filters.

The Worker registers the repeat-safe writes in [writes.py](writes.py). These Flow types change the configured Ashby account. Each returns the documented resource metadata after Ashby confirms the operation.

The Worker also registers the bounded writes in [bounded_writes.py](bounded_writes.py). A create can select `uncertain` after an unconfirmed provider response. `changeApplicationStage` checks the current application stage before resending a potentially accepted request.
