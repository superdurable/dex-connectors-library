// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { SurveyMonkeyClient } from '../src/client.js';
import { ListSurveysInputSchema, GetResponseInputSchema, GetSurveyInputSchema, CreateSurveyInputSchema, UpdateSurveyInputSchema, DeleteSurveyInputSchema, ListCollectorsInputSchema, GetCollectorInputSchema, CreateCollectorInputSchema, UpdateCollectorInputSchema, DeleteCollectorInputSchema, ListResponsesInputSchema, DeleteResponseInputSchema, type CollectorMetadata, type CreateCollectorInput, type CreateSurveyInput, type DeleteCollectorInput, type DeleteCollectorOutput, type DeleteResponseInput, type DeleteResponseOutput, type DeleteSurveyInput, type DeleteSurveyOutput, type SurveyMetadata, type UpdateCollectorInput, type UpdateSurveyInput } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/surveymonkey/scenarios.json', import.meta.url));
const connection = { provider: 'surveymonkey', name: 'surveymonkey' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeSurveyMonkey, '/v3'));

async function invokeSurveyMonkey(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const client = new SurveyMonkeyClient({ baseUrl: 'http://127.0.0.1:12345/v3' }, new StaticCredentialProvider([[connection, { accessToken: new SecretString('test-token') }]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'surveymonkey', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'listSurveys': return client.listSurveys().invoke(call, ListSurveysInputSchema.parse(scenario.input));
    case 'getResponse': return client.getResponse().invoke(call, GetResponseInputSchema.parse(scenario.input));
    case 'getSurvey': return client.getSurvey().invoke(call, GetSurveyInputSchema.parse(scenario.input));
    case 'createSurvey': {
      const input = CreateSurveyInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createSurvey(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreateSurveyInput, SurveyMetadata>, call, input),
        error => error instanceof RetryError);
    }
    case 'updateSurvey': {
      const input = UpdateSurveyInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateSurvey(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateSurveyInput, SurveyMetadata>, call, input),
        error => error instanceof RetryError);
    }
    case 'deleteSurvey': {
      const input = DeleteSurveyInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.deleteSurvey(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<DeleteSurveyInput, DeleteSurveyOutput>, call, input),
        error => error instanceof RetryError);
    }
    case 'listCollectors': return client.listCollectors().invoke(call, ListCollectorsInputSchema.parse(scenario.input));
    case 'getCollector': return client.getCollector().invoke(call, GetCollectorInputSchema.parse(scenario.input));
    case 'createCollector': {
      const input = CreateCollectorInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createCollector(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreateCollectorInput, CollectorMetadata>, call, input),
        error => error instanceof RetryError);
    }
    case 'updateCollector': {
      const input = UpdateCollectorInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateCollector(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateCollectorInput, CollectorMetadata>, call, input),
        error => error instanceof RetryError);
    }
    case 'deleteCollector': {
      const input = DeleteCollectorInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.deleteCollector(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<DeleteCollectorInput, DeleteCollectorOutput>, call, input),
        error => error instanceof RetryError);
    }
    case 'listResponses': return client.listResponses().invoke(call, ListResponsesInputSchema.parse(scenario.input));
    case 'deleteResponse': {
      const input = DeleteResponseInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.deleteResponse(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<DeleteResponseInput, DeleteResponseOutput>, call, input),
        error => error instanceof RetryError);
    }
    default: throw new Error(`unknown SurveyMonkey operation ${scenario.operation}`);
  }
}
