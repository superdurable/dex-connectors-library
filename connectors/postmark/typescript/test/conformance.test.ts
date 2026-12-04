// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, type ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { PostmarkClient } from '../src/client.js';
import * as models from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/postmark/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'postmark', name: 'postmark' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokePostmark));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokePostmark(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new PostmarkClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiKey: new SecretString('test-secret-token') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'postmark', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listOutboundMessages') return client.listOutboundMessages().invoke(call, models.ListOutboundMessagesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getMessageDetails') return client.getMessageDetails().invoke(call, models.GetMessageDetailsInputSchema.parse(scenario.input));
  if (scenario.operation === 'sendEmail') return productionMutation(client.sendEmail(), call, models.SendEmailInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listTemplates') return client.listTemplates().invoke(call, models.ListTemplatesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getTemplate') return client.getTemplate().invoke(call, models.GetTemplateInputSchema.parse(scenario.input));
  if (scenario.operation === 'createTemplate') return productionMutation(client.createTemplate(), call, models.CreateTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateTemplate') return productionMutation(client.updateTemplate(), call, models.UpdateTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteTemplate') return productionMutation(client.deleteTemplate(), call, models.DeleteTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listBounces') return client.listBounces().invoke(call, models.ListBouncesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getBounce') return client.getBounce().invoke(call, models.GetBounceInputSchema.parse(scenario.input));
  if (scenario.operation === 'activateBounce') return productionMutation(client.activateBounce(), call, models.ActivateBounceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listSuppressions') return client.listSuppressions().invoke(call, models.ListSuppressionsInputSchema.parse(scenario.input));
  if (scenario.operation === 'createSuppression') return productionMutation(client.createSuppression(), call, models.CreateSuppressionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteSuppression') return productionMutation(client.deleteSuppression(), call, models.DeleteSuppressionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendEmailWithTemplate') return productionMutation(client.sendEmailWithTemplate(), call, models.SendEmailWithTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listInboundMessages') return client.listInboundMessages().invoke(call, models.ListInboundMessagesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInboundMessageDetails') return client.getInboundMessageDetails().invoke(call, models.GetInboundMessageDetailsInputSchema.parse(scenario.input));
  if (scenario.operation === 'bypassInboundMessage') return productionMutation(client.bypassInboundMessage(), call, models.InboundMessageActionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'retryInboundMessage') return productionMutation(client.retryInboundMessage(), call, models.InboundMessageActionInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Postmark operation ${scenario.operation}`);
}
