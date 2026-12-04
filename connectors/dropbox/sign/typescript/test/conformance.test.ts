// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { DropboxSignClient } from '../src/client.js';
import { GetSignatureRequestInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

import {
  ListSignatureRequestsInputSchema,
  ListTemplatesInputSchema,
  RemindSignatureRequestInputSchema,
  SendSignatureRequestInputSchema,
  SendSignatureRequestWithTemplateInputSchema,
  TemplateIdentityInputSchema,
  UpdateSignerNameInputSchema,
} from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/dropbox/sign/scenarios.json', import.meta.url));
const connection = { provider: 'dropbox-sign', name: 'dropbox-sign' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeDropboxSign, '/v3'));

async function invokeDropboxSign(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString }]> = [[connection, { apiKey: new SecretString('sample-dropbox-sign-api-key') }]];
  const client = new DropboxSignClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'dropbox-sign', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getSignatureRequest') return client.getSignatureRequest().invoke(call, GetSignatureRequestInputSchema.parse(scenario.input));
  if (scenario.operation === 'listSignatureRequests') return client.listSignatureRequests().invoke(call, ListSignatureRequestsInputSchema.parse(scenario.input));
  if (scenario.operation === 'sendSignatureRequest') return productionMutation(client.sendSignatureRequest(), call, SendSignatureRequestInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendSignatureRequestWithTemplate') return productionMutation(client.sendSignatureRequestWithTemplate(), call, SendSignatureRequestWithTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelIncompleteSignatureRequest') return productionMutation(client.cancelIncompleteSignatureRequest(), call, GetSignatureRequestInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'remindSignatureRequest') return productionMutation(client.remindSignatureRequest(), call, RemindSignatureRequestInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateSignerName') return productionMutation(client.updateSignerName(), call, UpdateSignerNameInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listTemplates') return client.listTemplates().invoke(call, ListTemplatesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getTemplate') return client.getTemplate().invoke(call, TemplateIdentityInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteTemplate') return productionMutation(client.deleteTemplate(), call, TemplateIdentityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown DropboxSign operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(mutation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(mutation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}
