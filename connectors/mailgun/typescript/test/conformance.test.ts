// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, RetryError, runMutation, type Mutation, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, type HeartbeatContext, loadScenarios, replay, scenarioCall, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { MailgunClient } from '../src/client.js';
import { GetEventsInputSchema, ListDomainsInputSchema, SendMessageInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/mailgun/scenarios.json', import.meta.url), { exactIntegerInputs: operation => operation === "listDomains" });
const connection = { provider: 'mailgun', name: 'mailgun' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeMailgun));

async function invokeMailgun(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const send = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new MailgunClient({ baseUrl: 'http://127.0.0.1', maxResponseBytes: scenario.name === 'sendMessage-oversized' ? 16 : 1048576 }, {
    resolve: async () => ({ apiKey: new SecretString(scenario.name.endsWith('-missing-credentials') ? '' : 'test-key-123') }),
  }, { send });
  const call = scenarioCall(scenario, connection, 'mailgun', context) as Call;
  if (scenario.operation === 'sendMessage') {
    const input = SendMessageInputSchema.parse(scenario.input);
    if (!scenario.idempotencyKey) throw new Error('Missing production correlation key');
    return invokeProductionMutation(client.sendMessage(), scenario.idempotencyKey,
      operation => runMutation(operation as Mutation<typeof input, {id:string}>, call, input),
      error => error instanceof RetryError);
  }
  if (scenario.operation === 'getEvents') return client.getEvents().invoke(call, GetEventsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listDomains') return client.listDomains().invoke(call, ListDomainsInputSchema.parse(scenario.input));
  throw new Error(`unknown Mailgun operation ${scenario.operation}`);
}
