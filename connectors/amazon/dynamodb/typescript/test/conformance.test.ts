// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AmazonDynamoDBClient } from '../src/client.js';
import { DeleteItemInputSchema, GetItemInputSchema, PutItemInputSchema, ScanItemsInputSchema, UpdateItemInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/amazon/dynamodb/scenarios.json', import.meta.url));
const connection = { provider: 'amazon-dynamodb', name: 'amazon-dynamodb' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAmazonDynamoDB, ''));

async function invokeAmazonDynamoDB(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { accessKeyId: SecretString; secretAccessKey: SecretString; sessionToken: SecretString }]> = [[connection, { accessKeyId: new SecretString('AKIADYNAMOCONNECTOR'), secretAccessKey: new SecretString('dynamodb-test-secret'), sessionToken: new SecretString('') }]];
  const client = new AmazonDynamoDBClient({ endpoint: 'http://127.0.0.1:12345', region: 'eu-west-1' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
    now: () => new Date('2026-10-30T00:00:00Z'),
  });
  const call = scenarioCall(scenario, connection, 'amazon-dynamodb', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'getItem': return client.getItem().invoke(call, GetItemInputSchema.parse(scenario.input));
    case 'putItem': return mutation(client.putItem(), PutItemInputSchema.parse(scenario.input));
    case 'updateItem': return mutation(client.updateItem(), UpdateItemInputSchema.parse(scenario.input));
    case 'deleteItem': return mutation(client.deleteItem(), DeleteItemInputSchema.parse(scenario.input));
    case 'scanItems': return client.scanItems().invoke(call, ScanItemsInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Amazon DynamoDB operation ${scenario.operation}`);
  }
}
