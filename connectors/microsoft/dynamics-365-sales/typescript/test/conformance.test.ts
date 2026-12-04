// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { MicrosoftDynamics365SalesClient } from '../src/client.js';
import { CreateAccountInputSchema, DeleteAccountInputSchema, FindContactInputSchema, GetAccountInputSchema, ListAccountsInputSchema, UpdateAccountInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/microsoft/dynamics-365-sales/scenarios.json', import.meta.url));
const connection = { provider: 'microsoft-dynamics-365-sales', name: 'microsoft-dynamics-365-sales' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeMicrosoftDynamics365Sales, ''));

async function invokeMicrosoftDynamics365Sales(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { clientSecret: SecretString }]> = [[connection, { clientSecret: new SecretString('test-client-secret') }]];
  const client = new MicrosoftDynamics365SalesClient({ environmentUrl: 'http://127.0.0.1:12345', tenantId: '11111111-1111-4111-8111-111111111111', clientId: '22222222-2222-4222-8222-222222222222' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
    tokenEndpoint: 'http://127.0.0.1:12345/token',
  });
  const call = scenarioCall(scenario, connection, 'microsoft-dynamics-365-sales', context) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'findContact': return client.findContact().invoke(call, FindContactInputSchema.parse(scenario.input));
    case 'listAccounts': return client.listAccounts().invoke(call, ListAccountsInputSchema.parse(scenario.input));
    case 'getAccount': return client.getAccount().invoke(call, GetAccountInputSchema.parse(scenario.input));
    case 'createAccount': return mutation(client.createAccount(), CreateAccountInputSchema.parse(scenario.input));
    case 'updateAccount': return mutation(client.updateAccount(), UpdateAccountInputSchema.parse(scenario.input));
    case 'deleteAccount': return mutation(client.deleteAccount(), DeleteAccountInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Microsoft Dynamics 365 Sales operation ${scenario.operation}`);
  }
}
