// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type Scenario, type HeartbeatContext } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { PagerDutyClient } from '../src/client.js';
import { GetIncidentInputSchema, ListIncidentsInputSchema, ListIncidentNotesInputSchema, ListLogEntriesInputSchema, GetLogEntryInputSchema, GetUserInputSchema, UpdateIncidentInputSchema, CreateIncidentInputSchema, CreateIncidentNoteInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/pagerduty/scenarios.json', import.meta.url));
const connection = { provider: 'pagerduty', name: 'pagerduty' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokePagerDuty));

async function invokePagerDuty(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new PagerDutyClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('test-secret-token') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'pagerduty', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listIncidents') return client.listIncidents().invoke(call, ListIncidentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getIncident') return client.getIncident().invoke(call, GetIncidentInputSchema.parse(scenario.input));
  if (scenario.operation === 'listIncidentNotes') return client.listIncidentNotes().invoke(call, ListIncidentNotesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listLogEntries') return client.listLogEntries().invoke(call, ListLogEntriesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getLogEntry') return client.getLogEntry().invoke(call, GetLogEntryInputSchema.parse(scenario.input));
  if (scenario.operation === 'getUser') return client.getUser().invoke(call, GetUserInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateIncident') return mutation(client.updateIncident(), call, UpdateIncidentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createIncident') return mutation(client.createIncident(), call, CreateIncidentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createIncidentNote') return mutation(client.createIncidentNote(), call, CreateIncidentNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown PagerDuty operation ${scenario.operation}`);
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
