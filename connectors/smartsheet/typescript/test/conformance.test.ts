// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { Client } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/smartsheet/scenarios.json', import.meta.url));
const connection = { provider: 'smartsheet', name: 'smartsheet' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeSmartsheet));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeSmartsheet(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('test-secret-key') }]];
  const client = new Client({ baseUrl: 'http://127.0.0.1:12345/2.0' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'smartsheet', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listSheets') return client.listSheets().invoke(call, models.ListSheetsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSheet') return client.getSheet().invoke(call, models.GetSheetInputSchema.parse(scenario.input));
  if (scenario.operation === 'getRow') return client.getRow().invoke(call, models.GetRowInputSchema.parse(scenario.input));
  if (scenario.operation === 'listColumns') return client.listColumns().invoke(call, models.ListColumnsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getColumn') return client.getColumn().invoke(call, models.GetColumnInputSchema.parse(scenario.input));
  if (scenario.operation === 'getFolder') return client.getFolder().invoke(call, models.GetFolderInputSchema.parse(scenario.input));
  if (scenario.operation === 'listWorkspaces') return client.listWorkspaces().invoke(call, models.ListWorkspacesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getWorkspace') return client.getWorkspace().invoke(call, models.GetWorkspaceInputSchema.parse(scenario.input));
  if (scenario.operation === 'addRow') return productionMutation(client.addRow(), call, models.AddRowInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateRow') return productionMutation(client.updateRow(), call, models.UpdateRowInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteRow') return productionMutation(client.deleteRow(), call, models.DeleteRowInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createSheetInWorkspace') return productionMutation(client.createSheetInWorkspace(), call, models.CreateSheetInWorkspaceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createSheetInFolder') return productionMutation(client.createSheetInFolder(), call, models.CreateSheetInFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSheet') return productionMutation(client.updateSheet(), call, models.UpdateSheetInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteSheet') return productionMutation(client.deleteSheet(), call, models.DeleteSheetInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'addColumn') return productionMutation(client.addColumn(), call, models.AddColumnInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateColumn') return productionMutation(client.updateColumn(), call, models.UpdateColumnInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteColumn') return productionMutation(client.deleteColumn(), call, models.DeleteColumnInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createFolderInWorkspace') return productionMutation(client.createFolderInWorkspace(), call, models.CreateFolderInWorkspaceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createFolderInFolder') return productionMutation(client.createFolderInFolder(), call, models.CreateFolderInFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateFolder') return productionMutation(client.updateFolder(), call, models.UpdateFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteFolder') return productionMutation(client.deleteFolder(), call, models.DeleteFolderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createWorkspace') return productionMutation(client.createWorkspace(), call, models.CreateWorkspaceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateWorkspace') return productionMutation(client.updateWorkspace(), call, models.UpdateWorkspaceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteWorkspace') return productionMutation(client.deleteWorkspace(), call, models.DeleteWorkspaceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Smartsheet operation ${scenario.operation}`);
}
