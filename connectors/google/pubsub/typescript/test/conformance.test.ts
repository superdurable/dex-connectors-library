// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { PubSubClient } from '../src/client.js';
import { AcknowledgeMessagesInputSchema, CreateSubscriptionInputSchema, CreateTopicInputSchema, DeleteSubscriptionInputSchema, DeleteTopicInputSchema, GetSubscriptionInputSchema, GetTopicInputSchema, ListSubscriptionsInputSchema, ListTopicsInputSchema, PublishMessageInputSchema, PullMessagesInputSchema, UpdateSubscriptionLabelsInputSchema, UpdateTopicLabelsInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/google/pubsub/scenarios.json', import.meta.url));
const connection = { provider: 'google-pubsub', name: 'google-pubsub' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokePubSub, ''));

async function invokePubSub(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials = {
    oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
    accessToken: new SecretString('test-google-pubsub-token'), refreshToken: new SecretString('synthetic-refresh-token'),
  };
  const client = new PubSubClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider([[connection, credentials]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'google-pubsub', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'publishMessage') return productionMutation(client.publishMessage(), call, PublishMessageInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'pullMessages') return client.pullMessages().invoke(call, PullMessagesInputSchema.parse(scenario.input));
  if (scenario.operation === 'acknowledgeMessages') return productionMutation(client.acknowledgeMessages(), call, AcknowledgeMessagesInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSubscriptions') return client.listSubscriptions().invoke(call, ListSubscriptionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSubscription') return client.getSubscription().invoke(call, GetSubscriptionInputSchema.parse(scenario.input));
  if (scenario.operation === 'createSubscription') return productionMutation(client.createSubscription(), call, CreateSubscriptionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSubscriptionLabels') return productionMutation(client.updateSubscriptionLabels(), call, UpdateSubscriptionLabelsInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteSubscription') return productionMutation(client.deleteSubscription(), call, DeleteSubscriptionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getTopic') return client.getTopic().invoke(call, GetTopicInputSchema.parse(scenario.input));
  if (scenario.operation === 'createTopic') return productionMutation(client.createTopic(), call, CreateTopicInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateTopicLabels') return productionMutation(client.updateTopicLabels(), call, UpdateTopicLabelsInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteTopic') return productionMutation(client.deleteTopic(), call, DeleteTopicInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listTopics') return client.listTopics().invoke(call, ListTopicsInputSchema.parse(scenario.input));
  throw new Error(`unknown PubSub operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
