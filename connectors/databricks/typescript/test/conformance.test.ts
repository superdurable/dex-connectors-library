// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { DatabricksClient } from '../src/client.js';
import { GetJobRunInputSchema, CreateJobInputSchema, UpdateJobNameInputSchema, DeleteJobInputSchema, ListJobsInputSchema, GetJobInputSchema, ListJobRunsInputSchema, RunJobInputSchema, CancelJobRunInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, type HeartbeatContext, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/databricks/scenarios.json', import.meta.url));
const connection = { provider: 'databricks', name: 'databricks' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeDatabricks, '/api'));

async function invokeDatabricks(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiToken: SecretString }]> = [[connection, { apiToken: new SecretString('sample-databricks-api-token') }]];
  const client = new DatabricksClient({ baseUrl: 'http://127.0.0.1:12345/api' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: context as unknown as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'databricks', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'getJobRun') return client.getJobRun().invoke(call, GetJobRunInputSchema.parse(scenario.input));
  if (scenario.operation === 'createJob') return mutation(client.createJob(), call, CreateJobInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateJobName') return mutation(client.updateJobName(), call, UpdateJobNameInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteJob') return mutation(client.deleteJob(), call, DeleteJobInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listJobs') return client.listJobs().invoke(call, ListJobsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getJob') return client.getJob().invoke(call, GetJobInputSchema.parse(scenario.input));
  if (scenario.operation === 'listJobRuns') return client.listJobRuns().invoke(call, ListJobRunsInputSchema.parse(scenario.input));
  if (scenario.operation === 'runJob') return mutation(client.runJob(), call, RunJobInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelJobRun') return mutation(client.cancelJobRun(), call, CancelJobRunInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Databricks operation ${scenario.operation}`);
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
