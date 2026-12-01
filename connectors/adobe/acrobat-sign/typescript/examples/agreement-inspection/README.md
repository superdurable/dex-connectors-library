# Adobe Acrobat Sign TypeScript agreement inspection

This runnable Flow calls `getAgreement` through the static `adobe-acrobat-sign` connection and persists the selected status. Optional branches are unwired and fail the Flow when selected. Configure `integration_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/adobe/acrobat-sign/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <agreement-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.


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

From `connectors/adobe/acrobat-sign/typescript`, validate the Flow Definition Graphs:

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-adobe-acrobat-sign
for flow in AcrobatSignAgreementListing AcrobatSignAgreementVisibility AcrobatSignSigningReminder AcrobatSignAgreementCancellation; do
  dexcli visualize examples/agreement-inspection/management.ts --flow "$flow"     --typescript-compiler node_modules/typescript --schema-version 2.0     --json --open=false --out "/tmp/$flow"
done
```

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex server and run `npm run test:integration`.
