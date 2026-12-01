// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { AcrobatSignClient } from '../src/client.js';
import { CancelAgreementInputSchema, CreateAgreementReminderInputSchema, GetAgreementInputSchema, ListAgreementsInputSchema, UpdateAgreementVisibilityInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/adobe/acrobat-sign/scenarios.json', import.meta.url));
const connection = { provider: 'adobe-acrobat-sign', name: 'adobe-acrobat-sign' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeAcrobatSign, '/api/rest/v6'));

async function invokeAcrobatSign(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { integrationKey: SecretString }]> = [[connection, { integrationKey: new SecretString('sample-acrobat-sign-integration-key') }]];
  const client = new AcrobatSignClient({ baseUrl: 'http://127.0.0.1:12345/api/rest/v6' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'adobe-acrobat-sign', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'getAgreement': return client.getAgreement().invoke(call, GetAgreementInputSchema.parse(scenario.input));
    case 'listAgreements': return client.listAgreements().invoke(call, ListAgreementsInputSchema.parse(scenario.input));
    case 'cancelAgreement': return mutation(client.cancelAgreement(), CancelAgreementInputSchema.parse(scenario.input));
    case 'createAgreementReminder': return mutation(client.createAgreementReminder(), CreateAgreementReminderInputSchema.parse(scenario.input));
    case 'updateAgreementVisibility': return mutation(client.updateAgreementVisibility(), UpdateAgreementVisibilityInputSchema.parse(scenario.input));
    default: throw new Error(`unknown Acrobat Sign operation ${scenario.operation}`);
  }
}
