// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { FirestoreClient } from '../src/client.js';
import { ListDocumentsInputSchema, GetDocumentInputSchema, ListRootCollectionsInputSchema, RunDocumentQueryInputSchema, WriteDocumentInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/google/firestore/scenarios.json', import.meta.url));
const connection = { provider: 'google-firestore', name: 'google-firestore' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeFirestore, ''));

async function invokeFirestore(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials = {
    oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
    accessToken: new SecretString(scenario.name === 'createDocument-unavailable-credential' ? '' : 'test-google-firestore-token'), refreshToken: new SecretString('synthetic-refresh-token'),
  };
  const client = new FirestoreClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider([[connection, credentials]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'google-firestore', context) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'listDocuments': return client.listDocuments().invoke(call, ListDocumentsInputSchema.parse(scenario.input));
    case 'getDocument': return client.getDocument().invoke(call, GetDocumentInputSchema.parse(scenario.input));
    case 'listDocumentDetails': return client.listDocumentDetails().invoke(call, ListDocumentsInputSchema.parse(scenario.input));
    case 'createDocument': return mutation(client.createDocument(), WriteDocumentInputSchema.parse(scenario.input));
    case 'putDocument': return mutation(client.putDocument(), WriteDocumentInputSchema.parse(scenario.input));
    case 'deleteDocument': return mutation(client.deleteDocument(), GetDocumentInputSchema.parse(scenario.input));
    case 'runDocumentQuery': return client.runDocumentQuery().invoke(call, RunDocumentQueryInputSchema.parse(scenario.input));
    case 'listRootCollections': return client.listRootCollections().invoke(call, ListRootCollectionsInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Firestore operation ${scenario.operation}`);
  }
}
