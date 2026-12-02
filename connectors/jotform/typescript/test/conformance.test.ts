// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, type Mutation, SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { JotformClient } from '../src/client.js';
import { GetSubmissionInputSchema, ListFormsInputSchema, CreateFormInputSchema, CreateSubmissionInputSchema, GetFormInputSchema, ListFormSubmissionsInputSchema, UpdateFormTitleInputSchema, UpdateSubmissionInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, type HeartbeatContext, replay, type ExchangeRecorder, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/jotform/scenarios.json', import.meta.url));
const connection = { provider: 'jotform', name: 'jotform' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeJotform));

async function invokeJotform(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('test-key') }]];
  const client = new JotformClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call: Call = {
    context: context as unknown as Call['context'],
    id: scenario.callId, connection, operation: { connectorId: 'jotform', operationId: scenario.operation },
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  };
  if (scenario.operation === 'listForms') return client.listForms().invoke(call, ListFormsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSubmission') return client.getSubmission().invoke(call, GetSubmissionInputSchema.parse(scenario.input));
  if (scenario.operation === 'getForm') return client.getForm().invoke(call, GetFormInputSchema.parse(scenario.input));
  if (scenario.operation === 'listFormSubmissions') return client.listFormSubmissions().invoke(call, ListFormSubmissionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createForm') return mutation(client.createForm(), call, CreateFormInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateFormTitle') return mutation(client.updateFormTitle(), call, UpdateFormTitleInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteForm') return mutation(client.deleteForm(), call, GetFormInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createSubmission') return mutation(client.createSubmission(), call, CreateSubmissionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSubmission') return mutation(client.updateSubmission(), call, UpdateSubmissionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteSubmission') return mutation(client.deleteSubmission(), call, GetSubmissionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Jotform operation ${scenario.operation}`);
}

function mutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
