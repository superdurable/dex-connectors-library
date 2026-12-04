// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AmazonRedshiftClient } from '../src/client.js';
import { CancelStatementInputSchema, DescribeStatementInputSchema, ExecuteStatementInputSchema, GetStatementResultInputSchema, ListStatementsInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/amazon/redshift/scenarios.json', import.meta.url));
const connection = { provider: 'amazon-redshift', name: 'amazon-redshift' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAmazonRedshift, ''));

async function invokeAmazonRedshift(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { accessKeyId: SecretString; secretAccessKey: SecretString; sessionToken: SecretString }]> = [[connection, { accessKeyId: new SecretString('AKIAREDSHIFTCONNECTOR'), secretAccessKey: new SecretString('redshift-test-secret'), sessionToken: new SecretString('') }]];
  const client = new AmazonRedshiftClient({ endpoint: 'http://127.0.0.1:12345', region: 'eu-west-1' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
    now: () => new Date('2026-10-30T00:00:00Z'),
  });
  const call = scenarioCall(scenario, connection, 'amazon-redshift', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'getStatementResult': return client.getStatementResult().invoke(call, GetStatementResultInputSchema.parse(scenario.input));
    case 'describeStatement': return client.describeStatement().invoke(call, DescribeStatementInputSchema.parse(scenario.input));
    case 'listStatements': return client.listStatements().invoke(call, ListStatementsInputSchema.parse(scenario.input));
    case 'executeStatement': return mutation(client.executeStatement(), ExecuteStatementInputSchema.parse(scenario.input));
    case 'cancelStatement': return mutation(client.cancelStatement(), CancelStatementInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Amazon Redshift operation ${scenario.operation}`);
  }
}
