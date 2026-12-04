# Adobe Acrobat Sign Python agreement inspection

This runnable Flow calls `getAgreement` through the static `adobe-acrobat-sign` connection, persists the selected status, and completes. Optional branches are unwired and fail the Flow when selected. Configure `integration_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/adobe/acrobat-sign/python`, run `uv run python -m examples.agreement_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `AcrobatSignAgreementInspectionPython` with a unique Flow ID and input `{"agreementId":"3AAABLblqZNOTREALAGREEMENTID5_BjiH"}`. Replace the synthetic ID with one returned by Adobe Acrobat Sign.


## List or manage agreements

The same Worker registers four independent Flows using the static
`adobe-acrobat-sign` connection. Use a test account and test participants
for reminder and cancellation requests.

| Flow type | Example input |
| --- | --- |
| `AcrobatSignAgreementListing` | `{"pageSize":2}` |
| `AcrobatSignAgreementVisibility` | `{"agreementId":"<test-agreement-id>","visibility":"HIDE"}` |
| `AcrobatSignSigningReminder` | `{"agreementId":"<test-agreement-id>","recipientParticipantIds":["<test-participant-id>"]}` |
| `AcrobatSignAgreementCancellation` | `{"agreementId":"<disposable-agreement-id>"}` |

Find the agreement ID in the Acrobat Sign agreement URL or the creation
response. For reminders, get participant IDs from the agreement's
`/members` response. The reminder Flow schedules a notification, and the
cancellation Flow changes an active agreement's state. The visibility
Flow changes only the calling user's list.

From `connectors/adobe/acrobat-sign/python`, validate the Flow Definition Graphs:

```sh
for flow in AcrobatSignAgreementListing AcrobatSignAgreementVisibility AcrobatSignSigningReminder AcrobatSignAgreementCancellation; do
  dexcli visualize examples/agreement_inspection/management.py --flow "$flow"     --python .venv/bin/python --schema-version 2.0 --json --open=false --out "/tmp/$flow"
done
```

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex server and run
`uv run pytest examples/agreement_inspection/integration_test.py`.
