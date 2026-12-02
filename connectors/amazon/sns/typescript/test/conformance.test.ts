// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { readFileSync } from 'node:fs';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AmazonSNSClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const packageManifest = JSON.parse(readFileSync(new URL('../dex-connector.json', import.meta.url), 'utf8')) as { factories: { operationId?: string }[] };
const supportedOperations = new Set(packageManifest.factories.map(factory => factory.operationId).filter(Boolean));
const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/amazon/sns/scenarios.json', import.meta.url))
  .filter(scenario => supportedOperations.has(scenario.operation));
const connection = { provider: 'amazon-sns', name: 'amazon-sns' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAmazonSNS, ''));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeAmazonSNS(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { accessKeyId: SecretString; secretAccessKey: SecretString; sessionToken: SecretString }]> = [[connection, { accessKeyId: new SecretString('AKIASNSCONNECTOR'), secretAccessKey: new SecretString('sns-test-secret'), sessionToken: new SecretString('') }]];
  const client = new AmazonSNSClient({ endpoint: 'http://127.0.0.1:12345', region: 'eu-west-1' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
    now: () => new Date('2026-10-30T00:00:00Z'),
  });
  const call = scenarioCall(scenario, connection, 'amazon-sns', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listTopics') return client.listTopics().invoke(call, models.ListTopicsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createTopic') return productionMutation(client.createTopic(), call, models.CreateTopicInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteTopic') return productionMutation(client.deleteTopic(), call, models.TopicARNInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'setTopicAttribute') return productionMutation(client.setTopicAttribute(), call, models.SetTopicAttributeInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getTopicAttributes') return client.getTopicAttributes().invoke(call, models.TopicARNInputSchema.parse(scenario.input));
  if (scenario.operation === 'publishMessage') return productionMutation(client.publishMessage(), call, models.PublishMessageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'subscribeEndpoint') return productionMutation(client.subscribeEndpoint(), call, models.SubscribeEndpointInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSubscriptionsByTopic') return client.listSubscriptionsByTopic().invoke(call, models.ListSubscriptionsByTopicInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSubscriptions') return client.listSubscriptions().invoke(call, models.ListSubscriptionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSubscriptionAttributes') return client.getSubscriptionAttributes().invoke(call, models.SubscriptionARNInputSchema.parse(scenario.input));
  if (scenario.operation === 'setSubscriptionAttribute') return productionMutation(client.setSubscriptionAttribute(), call, models.SetSubscriptionAttributeInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'unsubscribeEndpoint') return productionMutation(client.unsubscribeEndpoint(), call, models.SubscriptionARNInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Amazon SNS operation ${scenario.operation}`);
}
