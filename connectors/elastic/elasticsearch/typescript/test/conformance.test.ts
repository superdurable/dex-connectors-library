// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import {
  RetryError,
  runMutation,
  SecretString,
  type Call,
  type Mutation,
} from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import {
  ElasticsearchClient,
  DeleteDocumentInputSchema,
  IndexDocumentInputSchema,
  SearchDocumentsInputSchema,
  type DeletedDocument,
  type IndexedDocument,
  type IndexResult,
  CreateDocumentInputSchema,
  GetDocumentInputSchema,
  IndexNameInputSchema,
  ListIndicesInputSchema,
  UpdateDocumentInputSchema,
} from '../src/index.js';
import {
  answerRecordedRequest,
  invokeProductionMutation,
  loadScenarios,
  replay,
  scenarioCall,
  type ExchangeRecorder,
  type HeartbeatContext,
  type Scenario,
} from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(
  new URL('../../../../../conformance/connectors/elastic/elasticsearch/scenarios.json', import.meta.url),
);
const connection = { provider: 'elasticsearch', name: 'elasticsearch' };
it.each(scenarios)('matches Go conformance: $name', (scenario) => replay(scenario, invokeElasticsearch));

async function invokeElasticsearch(
  scenario: Scenario,
  recorder: ExchangeRecorder,
  context: HeartbeatContext,
) {
  const sender = (request: ProviderRequest) =>
    answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before));
  const client = new ElasticsearchClient(
    { clusterUrl: 'http://127.0.0.1:12345' },
    { resolve: async () => ({ username: scenario.name === 'listIndices-missing-username' ? '' : 'dex_reader', password: new SecretString('fake-password') }) },
    { send: sender },
  );
  const call = scenarioCall(scenario, connection, 'elasticsearch', context, {
    reportProgress() {},
    writeText() {},
    hasProgressStream: () => false,
    hasTextStream: () => false,
  }) as Call;
  if (scenario.operation === 'indexDocument') {
    const input = IndexDocumentInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.indexDocument(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<typeof input, IndexedDocument>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'deleteDocument') {
    const input = DeleteDocumentInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.deleteDocument(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<typeof input, DeletedDocument>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'searchDocuments')
    return client.searchDocuments().invoke(call, SearchDocumentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createIndex') {
    const input = IndexNameInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.createIndex(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<typeof input, IndexResult>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'deleteIndex') {
    const input = IndexNameInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.deleteIndex(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<typeof input, IndexResult>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'getIndex')
    return client.getIndex().invoke(call, IndexNameInputSchema.parse(scenario.input));
  if (scenario.operation === 'listIndices')
    return client.listIndices().invoke(call, ListIndicesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDocument')
    return client.getDocument().invoke(call, GetDocumentInputSchema.parse(scenario.input));
  if (scenario.operation === 'createDocument') {
    const input = CreateDocumentInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.createDocument(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<typeof input, IndexedDocument>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'updateDocument') {
    const input = UpdateDocumentInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.updateDocument(),
      scenario.idempotencyKey!,
      (recording) => runMutation(recording as Mutation<typeof input, IndexedDocument>, call, input),
      (error) => error instanceof RetryError,
    );
  }
  throw new Error(`unknown Elasticsearch operation ${scenario.operation}`);
}
