// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { SecretString, RetryError, runMutation, type Mutation, type Call } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { NetlifyClient } from '../src/client.js';
import { GetSiteInputSchema, GetDeployInputSchema, DeleteSiteInputSchema, CancelDeployInputSchema, ListDeploysInputSchema, ListSitesInputSchema } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/netlify/scenarios.json', import.meta.url));
const connection = { provider: 'netlify', name: 'netlify' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeNetlify));

async function invokeNetlify(scenario: Scenario, recorder: ExchangeRecorder) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new NetlifyClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => {
      if (scenario.name === 'sites-missing-credentials') throw new Error('credentials unavailable');
      return { accessToken: new SecretString('test-accesstoken') };
    },
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'netlify', {
    flowId: 'netlify-conformance', cancellationSignal: new AbortController().signal,
  }, { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listSites') return client.listSites().invoke(call, ListSitesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listDeploys') return client.listDeploys().invoke(call, ListDeploysInputSchema.parse(scenario.input));
  if (scenario.operation === 'getSite') return client.getSite().invoke(call, GetSiteInputSchema.parse(scenario.input));
  if (scenario.operation === 'getDeploy') return client.getDeploy().invoke(call, GetDeployInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteSite') return replayMutation(client.deleteSite(), call, DeleteSiteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelDeploy') return replayMutation(client.cancelDeploy(), call, CancelDeployInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Netlify operation ${scenario.operation}`);
}

function replayMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
