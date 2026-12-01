// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { PandaDocClient } from '../src/client.js';
import { CreateDocumentInputSchema, DeleteDocumentInputSchema, GetDocumentInputSchema, ListDocumentsInputSchema, SendDocumentInputSchema, UpdateDocumentInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/pandadoc/scenarios.json', import.meta.url));
const connection = { provider: 'pandadoc', name: 'pandadoc' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokePandaDoc, '/public/v1'));

async function invokePandaDoc(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-pandadoc-api-key') }]];
  const client = new PandaDocClient({ baseUrl: 'http://127.0.0.1:12345/public/v1' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'pandadoc', context) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'getDocument': return client.getDocument().invoke(call, GetDocumentInputSchema.parse(scenario.input));
    case 'listDocuments': return client.listDocuments().invoke(call, ListDocumentsInputSchema.parse(scenario.input));
    case 'updateDocument': return mutation(client.updateDocument(), UpdateDocumentInputSchema.parse(scenario.input));
    case 'deleteDocument': return mutation(client.deleteDocument(), DeleteDocumentInputSchema.parse(scenario.input));
    case 'createDocument': return mutation(client.createDocument(), CreateDocumentInputSchema.parse(scenario.input));
    case 'sendDocument': return mutation(client.sendDocument(), SendDocumentInputSchema.parse(scenario.input));
    default: throw new Error(`unknown PandaDoc operation ${scenario.operation}`);
  }
}
