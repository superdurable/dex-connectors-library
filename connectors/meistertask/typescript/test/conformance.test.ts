// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { MeisterTaskClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const operations = new Set([
  'updateChecklistItem',
  'deleteChecklistItem',
  'updateChecklist',
  'deleteChecklist',
  'removeTaskLabel',
  'deleteComment',
  'updateSection',
  'updateProject',
  'updateTask',

  'getChecklist',
  'getChecklistItem',
  'getComment',
  'getProject',
  'getSection',
  'getTask',
  'listChecklistItems',
  'listComments',
  'listProjectLabels',
  'listProjects',
  'listSections',
  'listTaskChecklists',
  'listTaskLabels',
  'listTasks',
]);
const scenarios = loadScenarios(new URL('../../../../conformance/connectors/meistertask/scenarios.json', import.meta.url)).filter(scenario => operations.has(scenario.operation));
const connection = { provider: 'meistertask', name: 'meistertask' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeMeisterTask, '/api'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeMeisterTask(scenario: Scenario, recorder: ExchangeRecorder) {
  const credentials: Array<[typeof connection, { apiToken: SecretString }]> = [[connection, { apiToken: new SecretString('sample-meistertask-api-token') }]];
  const client = new MeisterTaskClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: { flowId: 'meistertask-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'meistertask', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getTask') return client.getTask().invoke(call, models.GetTaskInputSchema.parse(scenario.input));
  if (scenario.operation === 'listChecklistItems') return client.listChecklistItems().invoke(call, models.ListChecklistItemsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getChecklistItem') return client.getChecklistItem().invoke(call, models.GetChecklistItemInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTaskChecklists') return client.listTaskChecklists().invoke(call, models.ListTaskChecklistsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getChecklist') return client.getChecklist().invoke(call, models.GetChecklistInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProjectLabels') return client.listProjectLabels().invoke(call, models.ListProjectLabelsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTaskLabels') return client.listTaskLabels().invoke(call, models.ListTaskLabelsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listComments') return client.listComments().invoke(call, models.ListCommentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getComment') return client.getComment().invoke(call, models.GetCommentInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSections') return client.listSections().invoke(call, models.ListSectionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSection') return client.getSection().invoke(call, models.GetSectionInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProjects') return client.listProjects().invoke(call, models.ListProjectsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProject') return client.getProject().invoke(call, models.GetProjectInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTasks') return client.listTasks().invoke(call, models.ListTasksInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateChecklistItem') return productionMutation(client.updateChecklistItem(), call, models.UpdateChecklistItemInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteChecklistItem') return productionMutation(client.deleteChecklistItem(), call, models.DeleteChecklistItemInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateChecklist') return productionMutation(client.updateChecklist(), call, models.UpdateChecklistInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteChecklist') return productionMutation(client.deleteChecklist(), call, models.DeleteChecklistInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'removeTaskLabel') return productionMutation(client.removeTaskLabel(), call, models.RemoveTaskLabelInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteComment') return productionMutation(client.deleteComment(), call, models.DeleteCommentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSection') return productionMutation(client.updateSection(), call, models.UpdateSectionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateProject') return productionMutation(client.updateProject(), call, models.UpdateProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateTask') return productionMutation(client.updateTask(), call, models.UpdateTaskInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown MeisterTask operation ${scenario.operation}`);
}
