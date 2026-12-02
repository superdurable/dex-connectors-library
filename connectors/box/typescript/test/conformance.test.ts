// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import {
  RetryError, SecretString, runMutation,
  type Call, type CredentialRefreshDriver, type Mutation,
} from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { BoxClient } from '../src/client.js';
import * as models from '../src/models.js';
import {
  answerRecordedRequest, ExchangeRecorder, HeartbeatContext, invokeProductionMutation,
  loadScenarios, replay, scenarioCall, type Scenario,
} from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/box/scenarios.json', import.meta.url));
const connection = { provider: 'box', name: 'box' };

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeBoxAttempt));

async function invokeBoxAttempt(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: models.Credentials = {
    oauthClientId: 'client-id', oauthClientSecret: new SecretString('client-secret'),
    accessToken: new SecretString('test-token'), refreshToken: new SecretString('refresh-token'),
  };
  const driver: CredentialRefreshDriver<models.Credentials> = {
    refreshRequired: () => false,
    refresh: async () => { recorder.mismatches.push('unexpected credential refresh'); throw new Error('unexpected refresh'); },
  };
  const client = new BoxClient({
    baseUrl: 'http://127.0.0.1:12345', uploadBaseUrl: 'http://127.0.0.1:12345',
    maxResponseBytes: scenario.name === 'downloadFile-invalidResponse' ? 8 : 2_097_152,
    maxDownloadBytes: 8, maxUploadBytes: 8,
  }, { resolve: async () => credentials }, {
    refreshDriver: driver,
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'box', context) as Call;
  if (scenario.operation === 'downloadFile') return client.downloadFile().invoke(call, models.DownloadFileInputSchema.parse(scenario.input));
  if (scenario.operation === 'uploadFile') return productionMutation(client.uploadFile(), call, models.UploadFileInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createFolder') return productionMutation(client.createFolder(), call, models.CreateBoxFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'copyFile') return productionMutation(client.copyFile(), call, models.CopyBoxFileInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'copyFolder') return productionMutation(client.copyFolder(), call, models.CopyBoxFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateFile') return productionMutation(client.updateFile(), call, models.UpdateBoxFileInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateFolder') return productionMutation(client.updateFolder(), call, models.UpdateBoxFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'shareFile') return productionMutation(client.shareFile(), call, models.ShareBoxFileInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'shareFolder') return productionMutation(client.shareFolder(), call, models.ShareBoxFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createFile') return productionMutation(client.createFile(), call, models.CreateBoxFileInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getFile') return client.getFile().invoke(call, models.GetFileInputSchema.parse(scenario.input));
  if (scenario.operation === 'getFolder') return client.getFolder().invoke(call, models.GetFolderInputSchema.parse(scenario.input));
  if (scenario.operation === 'listFolderItems') return client.listFolderItems().invoke(call, models.ListFolderItemsInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchFiles') return client.searchFiles().invoke(call, models.SearchFilesInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchFolders') return client.searchFolders().invoke(call, models.SearchFoldersInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteFile') return productionMutation(client.deleteFile(), call, models.DeleteFileInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteFolder') return productionMutation(client.deleteFolder(), call, models.DeleteFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown operation ${scenario.operation}`);
}
