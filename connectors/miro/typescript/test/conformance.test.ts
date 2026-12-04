// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { MiroClient } from '../src/client.js';
import {
  GetBoardInputSchema, GetBoardItemInputSchema, ListBoardItemsInputSchema,
  ListBoardMembersInputSchema, ListBoardsInputSchema,
} from '../src/generated/models.js';
import { answerRecordedRequest, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/miro/scenarios.json', import.meta.url));
const connection = { provider: 'miro', name: 'miro' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeMiro, '/v2'));

async function invokeMiro(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { accessToken: SecretString }]> = [[connection, { accessToken: new SecretString('sample-miro-access-token') }]];
  const client = new MiroClient({ baseUrl: 'http://127.0.0.1:12345/v2' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'miro-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'miro', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  switch (scenario.operation) {
    case 'getBoard': return client.getBoard().invoke(call, GetBoardInputSchema.parse(scenario.input));
    case 'getBoardItem': return client.getBoardItem().invoke(call, GetBoardItemInputSchema.parse(scenario.input));
    case 'listBoardItems': return client.listBoardItems().invoke(call, ListBoardItemsInputSchema.parse(scenario.input));
    case 'listBoardMembers': return client.listBoardMembers().invoke(call, ListBoardMembersInputSchema.parse(scenario.input));
    case 'listBoards': return client.listBoards().invoke(call, ListBoardsInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Miro operation ${scenario.operation}`);
  }
}
