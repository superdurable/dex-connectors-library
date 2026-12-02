// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { MicrosoftAzureBlobClient } from '../src/client.js';
import { CreateContainerInputSchema, DeleteBlobInputSchema, DeleteContainerInputSchema, GetBlobInputSchema, GetContainerInputSchema, ListBlobsInputSchema, ListContainersInputSchema, PutBlobInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, replay, type ExchangeRecorder, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const fixtureURL = new URL('../../../../../conformance/connectors/microsoft/azure-blob/scenarios.json', import.meta.url);
const scenarios = (JSON.parse(readFileSync(process.env.CONNECTOR_CONFORMANCE_FIXTURE ?? fixtureURL, 'utf8')).scenarios as Scenario[]);
if (scenarios.some(scenario => 'pending' in scenario)) throw new Error('pending Azure Blob conformance scenario');
const connection = { provider: 'microsoft-azure-blob', name: 'microsoft-azure-blob' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeMicrosoftAzureBlob, ''));

async function invokeMicrosoftAzureBlob(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { accountKey: SecretString }]> = [[connection, { accountKey: new SecretString('c2VjcmV0LXRlc3Qta2V5') }]];
  const client = new MicrosoftAzureBlobClient({ endpoint: 'http://127.0.0.1:12345', accountName: 'exampleacct' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
    now: () => new Date('2026-10-30T00:00:00Z'),
  });
  const call: Call = {
    context: { flowId: 'azureblob-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'microsoft-azure-blob', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getBlob') return client.getBlob().invoke(call, GetBlobInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContainers') return client.listContainers().invoke(call, ListContainersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContainer') return client.getContainer().invoke(call, GetContainerInputSchema.parse(scenario.input));
  if (scenario.operation === 'createContainer') return mutation(client.createContainer(), call, CreateContainerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContainer') return mutation(client.deleteContainer(), call, DeleteContainerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listBlobs') return client.listBlobs().invoke(call, ListBlobsInputSchema.parse(scenario.input));
  if (scenario.operation === 'putBlob') return mutation(client.putBlob(), call, PutBlobInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteBlob') return mutation(client.deleteBlob(), call, DeleteBlobInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Azure Blob Storage operation ${scenario.operation}`);
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
