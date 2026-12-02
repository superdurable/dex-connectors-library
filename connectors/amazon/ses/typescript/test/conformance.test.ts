// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { readFileSync } from 'node:fs';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AmazonSESClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const packageManifest = JSON.parse(readFileSync(new URL('../dex-connector.json', import.meta.url), 'utf8')) as { factories: { operationId?: string }[] };
const supportedOperations = new Set(packageManifest.factories.map(factory => factory.operationId).filter(Boolean));
const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/amazon/ses/scenarios.json', import.meta.url))
  .filter(scenario => supportedOperations.has(scenario.operation));
const connection = { provider: 'amazon-ses', name: 'amazon-ses' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAmazonSES, ''));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeAmazonSES(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { accessKeyId: SecretString; secretAccessKey: SecretString; sessionToken: SecretString }]> = [[connection, { accessKeyId: new SecretString('AKIASESCONNECTOR'), secretAccessKey: new SecretString('ses-test-secret'), sessionToken: new SecretString('') }]];
  const client = new AmazonSESClient({ endpoint: 'http://127.0.0.1:12345', region: 'eu-west-1' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
    now: () => new Date('2026-10-30T00:00:00Z'),
  });
  const call = scenarioCall(scenario, connection, 'amazon-ses', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getEmailIdentity') return client.getEmailIdentity().invoke(call, models.GetEmailIdentityInputSchema.parse(scenario.input));
  if (scenario.operation === 'createEmailIdentity') return productionMutation(client.createEmailIdentity(), call, models.CreateEmailIdentityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listEmailIdentities') return client.listEmailIdentities().invoke(call, models.ListEmailIdentitiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteEmailIdentity') return productionMutation(client.deleteEmailIdentity(), call, models.DeleteEmailIdentityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendEmail') return productionMutation(client.sendEmail(), call, models.SendEmailInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createEmailTemplate') return productionMutation(client.createEmailTemplate(), call, models.CreateEmailTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getEmailTemplate') return client.getEmailTemplate().invoke(call, models.GetEmailTemplateInputSchema.parse(scenario.input));
  if (scenario.operation === 'listEmailTemplates') return client.listEmailTemplates().invoke(call, models.ListEmailTemplatesInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateEmailTemplate') return productionMutation(client.updateEmailTemplate(), call, models.UpdateEmailTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteEmailTemplate') return productionMutation(client.deleteEmailTemplate(), call, models.DeleteEmailTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendTemplatedEmail') return productionMutation(client.sendTemplatedEmail(), call, models.SendTemplatedEmailInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createCustomVerificationEmailTemplate') return productionMutation(client.createCustomVerificationEmailTemplate(), call, models.CreateCustomVerificationEmailTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'getCustomVerificationEmailTemplate') return client.getCustomVerificationEmailTemplate().invoke(call, models.GetCustomVerificationEmailTemplateInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCustomVerificationEmailTemplates') return client.listCustomVerificationEmailTemplates().invoke(call, models.ListCustomVerificationEmailTemplatesInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateCustomVerificationEmailTemplate') return productionMutation(client.updateCustomVerificationEmailTemplate(), call, models.UpdateCustomVerificationEmailTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCustomVerificationEmailTemplate') return productionMutation(client.deleteCustomVerificationEmailTemplate(), call, models.DeleteCustomVerificationEmailTemplateInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendCustomVerificationEmail') return productionMutation(client.sendCustomVerificationEmail(), call, models.SendCustomVerificationEmailInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Amazon SES operation ${scenario.operation}`);
}
