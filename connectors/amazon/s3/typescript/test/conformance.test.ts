// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { readFileSync } from 'node:fs';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { S3Client } from '../src/client.js';
import * as models from '../src/models.js';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const packageManifest = JSON.parse(readFileSync(new URL('../dex-connector.json', import.meta.url), 'utf8')) as { factories: { operationId?: string }[] };
const supportedOperations = new Set(packageManifest.factories.map(factory => factory.operationId).filter(Boolean));
const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/amazon/s3/scenarios.json', import.meta.url))
  .filter(scenario => supportedOperations.has(scenario.operation));
const noProgress = { reportProgress: () => {}, writeText: () => {}, hasProgressStream: () => false, hasTextStream: () => false };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeS3));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeS3(scenario: Scenario, recorder: ExchangeRecorder, context: unknown) {
  const send = (request: ProviderRequest) => {
    return answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  };
  const client = new S3Client({ endpoint: 'http://127.0.0.1:12345', region: 'eu-west-1', defaultBucket: 'acme-reports' }, {
    resolve: async () => ({ accessKeyId: new SecretString('AKIAS3CONNECTORTEST1'), secretAccessKey: new SecretString('s3-connector-test/secret+value') }),
  }, { send, now: () => new Date('2026-10-25T09:00:00Z') });
  const call = scenarioCall(scenario, { provider: 'amazon-s3', name: 's3-test' }, 'amazon-s3', context, noProgress) as Call;
  if (scenario.operation === 'listObjects') return client.listObjects().invoke(call, models.ListObjectsInputSchema.parse(scenario.input));
  if (scenario.operation === 'headObject') return client.headObject().invoke(call, models.HeadObjectInputSchema.parse(scenario.input));
  if (scenario.operation === 'getObjectText') return client.getObjectText().invoke(call, models.GetObjectTextInputSchema.parse(scenario.input));
  if (scenario.operation === 'putObject') {
    const operation = client.putObject() as Mutation<models.PutObjectInput, models.StoredObject>;
    const input = models.PutObjectInputSchema.parse(scenario.input);
    return invokeProductionMutation(operation, scenario.idempotencyKey!,
      recording => runMutation(recording as Mutation<models.PutObjectInput, models.StoredObject>, call, input), error => error instanceof RetryError);
  }
  if (scenario.operation === 'listBuckets') return client.listBuckets().invoke(call, models.ListBucketsInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteBucket') return productionMutation(client.deleteBucket(), call, models.DeleteBucketInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createFolder') return productionMutation(client.createFolder(), call, models.CreateFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteFolder') return productionMutation(client.deleteFolder(), call, models.DeleteFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listFolders') return client.listFolders().invoke(call, models.ListFoldersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getObjectBytes') return client.getObjectBytes().invoke(call, models.GetObjectBytesInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteObject') return productionMutation(client.deleteObject(), call, models.DeleteObjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createBucket') return productionMutation(client.createBucket(), call, models.CreateBucketInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'copyObject') return productionMutation(client.copyObject(), call, models.CopyObjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown S3 operation ${scenario.operation}`);
}
