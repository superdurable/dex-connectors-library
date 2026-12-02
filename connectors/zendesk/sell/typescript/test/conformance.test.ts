// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, type Mutation, SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { ZendeskSellClient } from '../src/client.js';
import { CreateLeadInputSchema, CreateRecordInputSchema, DeleteLeadInputSchema, DeleteRecordInputSchema, GetLeadInputSchema, GetRecordInputSchema, ListLeadsInputSchema, ListRecordsInputSchema, UpdateLeadInputSchema, UpdateRecordInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, type HeartbeatContext, replay, type ExchangeRecorder, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/zendesk/sell/scenarios.json', import.meta.url));
const connection = { provider: 'zendesk-sell', name: 'zendesk-sell' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeZendeskSell, '/v2'));

async function invokeZendeskSell(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { accessToken: SecretString }]> = scenario.name === 'listLeads-defect' ? [] : [[connection, { accessToken: new SecretString('test-token') }]];
  const client = new ZendeskSellClient({ baseUrl: 'http://127.0.0.1:12345/v2' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: context as unknown as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'zendesk-sell', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'listLeads') return client.listLeads().invoke(call, ListLeadsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getLead') return client.getLead().invoke(call, GetLeadInputSchema.parse(scenario.input));
  if (scenario.operation === 'listRecords') return client.listRecords().invoke(call, ListRecordsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getRecord') return client.getRecord().invoke(call, GetRecordInputSchema.parse(scenario.input));
  if (scenario.operation === 'createRecord') return mutation(client.createRecord(), call, CreateRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateRecord') return mutation(client.updateRecord(), call, UpdateRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteRecord') return mutation(client.deleteRecord(), call, DeleteRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createLead') return mutation(client.createLead(), call, CreateLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateLead') return mutation(client.updateLead(), call, UpdateLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteLead') return mutation(client.deleteLead(), call, DeleteLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown ZendeskSell operation ${scenario.operation}`);
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
