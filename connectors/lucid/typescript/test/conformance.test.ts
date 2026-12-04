// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { newConnectionWithOperations } from '../src/index.js';
import { Mock } from '../src/mock.js';
import { LucidClient } from '../src/client.js';
import {
  GetDocumentInputSchema,
  SearchDocumentsInputSchema,
  ListDocumentsInputSchema,
} from '../src/generated/models.js';
import {
  answerRecordedRequest,
  loadScenarios,
  replay,
  type ExchangeRecorder,
  type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(
  new URL('../../../../conformance/connectors/lucid/scenarios.json', import.meta.url),
);
const connection = { provider: 'lucid', name: 'lucid' };
it.each(scenarios)('matches Go conformance: $name', (scenario) => replay(scenario, invokeLucid, '/v1'));

async function invokeLucid(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [
    [
      connection,
      { apiKey: new SecretString(scenario.name.endsWith('-missingCredential') ? '' : 'sample-lucid-key') },
    ],
  ];
  const client = new LucidClient(
    {
      baseUrl: 'http://127.0.0.1:12345/v1',
      maxResponseBytes: scenario.name.endsWith('-smallLimit') ? 16 : 2097152,
    },
    new StaticCredentialProvider(credentials),
    {
      send: (request) =>
        answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before)),
    },
  );
  const call: Call = {
    context: {
      flowId: 'lucid-conformance',
      cancellationSignal: new AbortController().signal,
    } as Call['context'],
    id: scenario.callId,
    connection,
    operation: { connectorId: 'lucid', operationId: scenario.operation },
    reportProgress() {},
    writeText() {},
    hasProgressStream: () => false,
    hasTextStream: () => false,
  };
  if (scenario.operation === 'listDocuments')
    return client.listDocuments().invoke(call, ListDocumentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDocument')
    return client.getDocument().invoke(call, GetDocumentInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchDocuments')
    return client.searchDocuments().invoke(call, SearchDocumentsInputSchema.parse(scenario.input));
  throw new Error(`unknown Lucid operation ${scenario.operation}`);
}

it('preserves listing-only bindings and supplies all three scripted queries', () => {
  const mock = new Mock('lucid');
  const binding = newConnectionWithOperations({ listDocuments: () => mock.listDocuments() }, connection);
  expect(binding.operations.listDocuments()).toBe(mock.listDocuments());
  expect(() => binding.operations.getDocument()).toThrow('getDocument');
  expect(mock.connection().operations.searchDocuments()).toBe(mock.searchDocuments());
});
