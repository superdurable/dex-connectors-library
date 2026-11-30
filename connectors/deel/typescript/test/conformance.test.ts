// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { DeelClient } from '../src/client.js';
import { GetContractInputSchema, ListContractsInputSchema, ListContractTasksInputSchema, ListContractAmendmentsInputSchema, ListTerminationReasonsInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/deel/scenarios.json', import.meta.url));
const connection = { provider: 'deel', name: 'deel' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeDeel, '/api'));

async function invokeDeel(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { apiToken: SecretString }]> = [[connection, { apiToken: new SecretString(scenario.name === 'getContract-missingToken' ? '' : 'sample-deel-api-token') }]];
  const client = new DeelClient({ baseUrl: 'http://127.0.0.1:12345/api', maxResponseBytes: scenario.name === 'listContracts-oversized' ? 16 : 1 << 20 }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'deel-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'deel', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getContract') return client.getContract().invoke(call, GetContractInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContracts') return client.listContracts().invoke(call, ListContractsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContractTasks') return client.listContractTasks().invoke(call, ListContractTasksInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContractAmendments') return client.listContractAmendments().invoke(call, ListContractAmendmentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTerminationReasons') return client.listTerminationReasons().invoke(call, ListTerminationReasonsInputSchema.parse(scenario.input));
  throw new Error(`unknown Deel operation ${scenario.operation}`);
}
