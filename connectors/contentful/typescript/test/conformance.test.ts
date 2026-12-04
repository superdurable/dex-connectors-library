// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import { ContentfulClient } from '../src/client.js';
import { parseExactIntegerJSON, ContentfulPageInputSchema, GetAssetInputSchema, GetContentTypeInputSchema, GetSpaceInputSchema, GetEntryInputSchema, ListEntriesInputSchema } from '../src/generated/models.js';
import { ExchangeRecorder, loadScenarios, replay, withScenarioHTTPServer, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const fixture = new URL('../../../../conformance/connectors/contentful/scenarios.json', import.meta.url);
const scenarios = loadScenarios(fixture);
const recorded = parseExactIntegerJSON(readFileSync(fixture, 'utf8')) as { scenarios: { name: string; input: unknown }[] };
const inputs = new Map(recorded.scenarios.map(scenario => [scenario.name, scenario.input]));
const connection = { provider: 'contentful', name: 'contentful' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeContentful));
it('preserves the large integer from the Go-recorded response', async () => {
  const scenario = scenarios.find(candidate => candidate.name === 'getEntry-large-integer');
  if (!scenario) throw new Error('missing large integer conformance scenario');
  const recorder = new ExchangeRecorder(scenario);
  const attempt = await invokeContentful(scenario, recorder);
  recorder.finish();
  if (attempt.kind !== 'branch') throw new Error('expected a successful Query branch');
  if (!JSON.stringify(attempt.value).includes('"large":9007199254740994')) throw new Error('provider integer changed');
});

async function invokeContentful(scenario: Scenario, recorder: ExchangeRecorder) {
  return withScenarioHTTPServer(recorder, async baseUrl => {
    const client = new ContentfulClient({ baseUrl, maxResponseBytes: scenario.name === 'listAssets-oversized' ? 16 : 0 }, new StaticCredentialProvider([[connection, { deliveryToken: new SecretString(scenario.name === 'getSpace-missing-token' ? '' : 'test-token') }]]));
    const call: Call = {
      context: { flowId: 'contentful-conformance', cancellationSignal: new AbortController().signal } as Call['context'],
      id: scenario.callId, connection, operation: { connectorId: 'contentful', operationId: scenario.operation },
      reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false,
    };
    if (scenario.operation === 'getEntry') return client.getEntry().invoke(call, GetEntryInputSchema.parse(inputs.get(scenario.name)));
    if (scenario.operation === 'listEntries') return client.listEntries().invoke(call, ListEntriesInputSchema.parse(inputs.get(scenario.name)));
    if (scenario.operation === 'getAsset') return client.getAsset().invoke(call, GetAssetInputSchema.parse(inputs.get(scenario.name)));
    if (scenario.operation === 'listAssets') return client.listAssets().invoke(call, ContentfulPageInputSchema.parse(inputs.get(scenario.name)));
    if (scenario.operation === 'getContentType') return client.getContentType().invoke(call, GetContentTypeInputSchema.parse(inputs.get(scenario.name)));
    if (scenario.operation === 'listContentTypes') return client.listContentTypes().invoke(call, ContentfulPageInputSchema.parse(inputs.get(scenario.name)));
    if (scenario.operation === 'getSpace') return client.getSpace().invoke(call, GetSpaceInputSchema.parse(inputs.get(scenario.name)));
    if (scenario.operation === 'listLocales') return client.listLocales().invoke(call, ContentfulPageInputSchema.parse(inputs.get(scenario.name)));
    throw new Error(`unknown Contentful operation ${scenario.operation}`);
  });
}
