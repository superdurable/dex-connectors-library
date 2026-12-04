// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import {
  SecretString,
  StaticCredentialProvider,
  RetryError,
  runMutation,
  type Mutation,
  type Call,
} from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { PlaidClient } from '../src/client.js';
import {
  GetAccountsInputSchema,
  GetItemInputSchema,
  RemoveItemInputSchema,
  type RemoveItemInput,
  type ItemRemoval,
} from '../src/generated/models.js';
import {
  invokeProductionMutation,
  scenarioCall,
  type HeartbeatContext,
  answerRecordedRequest,
  loadScenarios,
  replay,
  type ExchangeRecorder,
  type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(
  new URL(
    '../../../../conformance/connectors/plaid/scenarios.json',
    import.meta.url,
  ),
);
const connection = { provider: 'plaid', name: 'plaid' };
it.each(scenarios)('matches Go conformance: $name', (scenario) =>
  replay(scenario, invokePlaid, '/api'),
);

async function invokePlaid(
  scenario: Scenario,
  recorder: ExchangeRecorder,
  context: HeartbeatContext,
) {
  const credentials: Array<
    [
      typeof connection,
      {
        clientId: SecretString;
        secret: SecretString;
        accessToken: SecretString;
      },
    ]
  > = [
    [
      connection,
      {
        clientId: new SecretString('sample-plaid-client-id'),
        secret: new SecretString('sample-plaid-secret'),
        accessToken: new SecretString('sample-plaid-access-token'),
      },
    ],
  ];
  const client = new PlaidClient(
    {
      baseUrl: 'http://127.0.0.1:12345/api',
      maxResponseBytes: scenario.name.endsWith('-over-limit') ? 12 : 1048576,
    },
    new StaticCredentialProvider(
      scenario.name.endsWith('-missing-credentials') ? [] : credentials,
    ),
    {
      send: (request) =>
        answerRecordedRequest(
          recorder,
          request,
          (before) => new ProviderTransportError(before),
        ),
    },
  );
  const call = scenarioCall(scenario, connection, 'plaid', context) as Call;
  if (scenario.operation === 'getItem')
    return client
      .getItem()
      .invoke(call, GetItemInputSchema.parse(scenario.input));
  if (scenario.operation === 'removeItem') {
    const input = RemoveItemInputSchema.parse(scenario.input);
    return invokeProductionMutation(
      client.removeItem(),
      scenario.idempotencyKey!,
      (recording) =>
        runMutation(
          recording as Mutation<RemoveItemInput, ItemRemoval>,
          call,
          input,
        ),
      (error) => error instanceof RetryError,
    );
  }
  if (scenario.operation === 'getAccounts')
    return client
      .getAccounts()
      .invoke(call, GetAccountsInputSchema.parse(scenario.input));
  throw new Error(`unknown Plaid operation ${scenario.operation}`);
}
