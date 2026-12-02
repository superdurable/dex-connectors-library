// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { RecurlyClient } from '../src/client.js';
import { GetAccountInputSchema, CancelSubscriptionInputSchema, CreateAccountInputSchema, CreatePlanInputSchema, DeletePlanInputSchema, GetInvoiceInputSchema, GetPlanInputSchema, GetSubscriptionInputSchema, ListAccountsInputSchema, ListInvoicesInputSchema, ListPlansInputSchema, ListSubscriptionsInputSchema, ReactivateAccountInputSchema, ReactivateSubscriptionInputSchema, RenamePlanInputSchema, SetAccountTimeZoneInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/recurly/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'recurly', name: 'recurly' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeRecurly, '/api'));

async function invokeRecurly(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-recurly-api-key') }]];
  const client = new RecurlyClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'recurly', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getAccount') return client.getAccount().invoke(call, GetAccountInputSchema.parse(scenario.input));
  if (scenario.operation === 'createAccount') return productionMutation(client.createAccount(), call, CreateAccountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'reactivateAccount') return productionMutation(client.reactivateAccount(), call, ReactivateAccountInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'setAccountTimeZone') return productionMutation(client.setAccountTimeZone(), call, SetAccountTimeZoneInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listAccounts') return client.listAccounts().invoke(call, ListAccountsInputSchema.parse(scenario.input));
  if (scenario.operation === 'reactivateSubscription') return productionMutation(client.reactivateSubscription(), call, ReactivateSubscriptionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelSubscription') return productionMutation(client.cancelSubscription(), call, CancelSubscriptionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getSubscription') return client.getSubscription().invoke(call, GetSubscriptionInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSubscriptions') return client.listSubscriptions().invoke(call, ListSubscriptionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'deletePlan') return productionMutation(client.deletePlan(), call, DeletePlanInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'renamePlan') return productionMutation(client.renamePlan(), call, RenamePlanInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createPlan') return productionMutation(client.createPlan(), call, CreatePlanInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getPlan') return client.getPlan().invoke(call, GetPlanInputSchema.parse(scenario.input));
  if (scenario.operation === 'listPlans') return client.listPlans().invoke(call, ListPlansInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInvoice') return client.getInvoice().invoke(call, GetInvoiceInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInvoices') return client.listInvoices().invoke(call, ListInvoicesInputSchema.parse(scenario.input));
  throw new Error(`unknown Recurly operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
