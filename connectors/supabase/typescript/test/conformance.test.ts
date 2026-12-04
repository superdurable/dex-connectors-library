// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { SupabaseClient } from '../src/client.js';
import { CreateRowInputSchema, DeleteRowInputSchema, GetRowInputSchema, SelectRowsInputSchema, UpdateRowInputSchema, UpsertRowsInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/supabase/scenarios.json', import.meta.url));
const connection = { provider: 'supabase', name: 'supabase' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeSupabase));

async function invokeSupabase(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const send = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new SupabaseClient({ baseUrl: 'http://127.0.0.1:12345/rest/v1' }, {
    resolve: async () => ({ apiKey: new SecretString('test-token') }),
  }, { send });
  const call = scenarioCall(scenario, connection, 'supabase', context, {
    reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
  }) as Call;
  const mutation = <Input, Output>(operation: Mutation<Input, Output>, input: Input) =>
    invokeProductionMutation(operation, scenario.idempotencyKey!, recording =>
      runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
  switch (scenario.operation) {
    case 'selectRows': return client.selectRows().invoke(call, SelectRowsInputSchema.parse(scenario.input));
    case 'getRow': return client.getRow().invoke(call, GetRowInputSchema.parse(scenario.input));
    case 'upsertRows': return mutation(client.upsertRows(), UpsertRowsInputSchema.parse(scenario.input));
    case 'createRow': return mutation(client.createRow(), CreateRowInputSchema.parse(scenario.input));
    case 'updateRow': return mutation(client.updateRow(), UpdateRowInputSchema.parse(scenario.input));
    case 'deleteRow': return mutation(client.deleteRow(), DeleteRowInputSchema.parse(scenario.input));
    default: throw new Error(`unknown operation ${scenario.operation}`);
  }
}
