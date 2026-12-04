# Text message delivery

Configure the static `twilio-messaging` connection in Dex Web as described in
[the connector README](../../README.md). From the TypeScript package directory,
run `npm ci`, start `dexcli dev`, set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC
address, and run `npm run example:run`. Start `TwilioTextMessageDelivery` with
`{"to":"+14155550123","body":"Ready for pickup."}`. The Flow sends one
message and reads its current status. Delivery may still be queued.

For a credential-free real Dex check, run `npm run example:integration` against
the same server. It uses the generated mock with a read retry and checks that
Dex completes the Flow with one send. The list and maintenance Flows use an inert Twilio transport to exercise the connector against synthetic responses.

Generate a strict Flow Definition Graph 2.0 from this directory with
`dexcli visualize examples/text-message-delivery/flow.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/twilio-messaging-typescript-fdg`.
The generated Step factories carry the provider identities; `flow.ts` gives
each Step a group and explanation.
The local Dex CLI currently reports `dynamic_step_target` for the generated
Step instances and `dynamic_class` for the factory target supplied to the
completion Step. Real Worker and Client execution passes; strict FDG output
remains unverified until Dex CLI can analyze this factory pattern.

## List or remove a test message

The same Worker registers `TwilioMessageListTypeScript` and
`TwilioMessageMaintenanceTypeScript` on `twilio-messaging`. The list Flow returns
one page of metadata without message bodies. The maintenance Flow blanks the
body of the selected message and then deletes its record. Use a disposable
message in a test account for the maintenance Flow.

From `connectors/twilio/messaging/typescript`, link the local manifest and generate
both strict FDG 2.0 graphs:

```sh
mkdir -p node_modules/@superdurable
ln -s ../.. node_modules/@superdurable/connector-twilio-messaging
for flow in TwilioMessageListTypeScript TwilioMessageMaintenanceTypeScript; do
  dexcli visualize examples/text-message-delivery/maintenance.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 --json \
    --open=false --out "/tmp/$flow"
done
```

With the Worker running, submit the list or replace the sample SID with a disposable message:

```sh
dexcli flow start twilio-list-ts-001 --flow-type TwilioMessageListTypeScript \
  --start-step-type ListTwilioExampleMessages --input '{"to":"+14155550123","pageSize":3}' --yes

dexcli flow start twilio-maintain-ts-001 --flow-type TwilioMessageMaintenanceTypeScript \
  --start-step-type RedactTwilioExampleMessage \
  --input '{"messageSid":"SMfedcba9876543210fedcba9876543210"}' --yes
```

The local Dex integration test checks metadata projection and verifies retries
when redaction returns a different SID or deletion returns an unconfirmed 404.
