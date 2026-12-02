// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, type ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { WiseClient } from '../src/client.js';
import * as models from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/wise/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'wise', name: 'wise' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeWise, '/api'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeWise(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new WiseClient({ baseUrl: 'http://127.0.0.1:12345/api' }, {
    resolve: async () => ({ apiToken: new SecretString('sample-wise-api-token') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'wise', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getTransfer') return client.getTransfer().invoke(call, models.GetTransferInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProfiles') return client.listProfiles().invoke(call, models.ListProfilesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProfile') return client.getProfile().invoke(call, models.GetProfileInputSchema.parse(scenario.input));
  if (scenario.operation === 'getBalance') return client.getBalance().invoke(call, models.GetBalanceInputSchema.parse(scenario.input));
  if (scenario.operation === 'createBalance') return productionMutation(client.createBalance(), call, models.CreateBalanceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listBalances') return client.listBalances().invoke(call, models.ListBalancesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listAvailableBalanceCurrencies') return client.listAvailableBalanceCurrencies().invoke(call, models.ListPayinCurrenciesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listPayinCurrencies') return client.listPayinCurrencies().invoke(call, models.ListPayinCurrenciesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listRecipients') return client.listRecipients().invoke(call, models.ListRecipientsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getExchangeRates') return client.getExchangeRates().invoke(call, models.GetExchangeRatesInputSchema.parse(scenario.input));
  if (scenario.operation === 'createQuote') return productionMutation(client.createQuote(), call, models.CreateQuoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getQuote') return client.getQuote().invoke(call, models.GetQuoteInputSchema.parse(scenario.input));
  if (scenario.operation === 'createTransfer') return productionMutation(client.createTransfer(), call, models.CreateTransferInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelTransfer') return productionMutation(client.cancelTransfer(), call, models.CancelTransferInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Wise operation ${scenario.operation}`);
}
