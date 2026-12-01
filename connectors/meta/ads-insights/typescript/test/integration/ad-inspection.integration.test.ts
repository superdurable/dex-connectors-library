// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { loadScenarios } from '../../../../../../conformance/runners/typescript/connector_scenarios.js';
import {
  GetAdInputSchema, GetInsightsInputSchema, ListMarketingObjectsInputSchema, MetaAdsInsightsClient,
  newConnection, type Connection, type Credentials,
} from '../../src/index.js';
import { ConnectionName, AdInspectionFlow } from '../../examples/ad-inspection/flow.js';
import { GetInsightsFlow } from '../../examples/ad-inspection/get-insights.js';
import { ListAdSetsFlow } from '../../examples/ad-inspection/list-ad-sets.js';
import { ListAdsFlow } from '../../examples/ad-inspection/list-ads.js';
import { ListCampaignsFlow } from '../../examples/ad-inspection/list-campaigns.js';

const scenarios = loadScenarios(new URL('../../../../../../conformance/connectors/meta/ads-insights/scenarios.json', import.meta.url));

it('retries getAd through real Dex', () =>
  verifyExample('getAd-success', AdInspectionFlow, GetAdInputSchema.parse), 120_000);
it('retries listAds through real Dex', () =>
  verifyExample('listAds-listed', ListAdsFlow, ListMarketingObjectsInputSchema.parse), 120_000);
it('retries listAdSets through real Dex', () =>
  verifyExample('listAdSets-listed', ListAdSetsFlow, ListMarketingObjectsInputSchema.parse), 120_000);
it('retries listCampaigns through real Dex', () =>
  verifyExample('listCampaigns-listed', ListCampaignsFlow, ListMarketingObjectsInputSchema.parse), 120_000);
it('retries getInsights through real Dex', () =>
  verifyExample('getInsights-listed', GetInsightsFlow, GetInsightsInputSchema.parse), 120_000);

async function verifyExample<Input>(
  scenarioName: string,
  ExampleFlow: new (connection: Connection) => Flow<Input>,
  decodeInput: (input: unknown) => Input,
): Promise<void> {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const scenario = scenarios.find(entry => entry.name === scenarioName);
  const recorded = scenario?.exchanges[0];
  if (!scenario || !recorded) throw new Error(`Missing Meta Ads Insights fixture ${scenarioName}`);
  const query = new URLSearchParams();
  for (const [key, values] of Object.entries(recorded.query ?? {}).sort()) {
    for (const value of Array.isArray(values) ? values : [values]) query.append(key, value);
  }
  const expectedPath = '/v25.0' + recorded.path + (query.size ? '?' + query.toString() : '');
  const receivedRequests: string[] = [];
  const server = createServer((request, response) => {
    receivedRequests.push(request.url ?? '');
    if (request.method !== 'GET' || request.url !== expectedPath) { response.writeHead(404).end(); return; }
    if (request.headers.authorization !== recorded.requestHeaders?.Authorization?.[0]) { response.writeHead(401).end(); return; }
    if (request.headers.accept !== 'application/json') { response.writeHead(400).end(); return; }
    if (receivedRequests.length === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(recorded.body);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Meta Ads Insights fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-meta-ads-insights-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { userAccessToken: new SecretString('test-marketing-token') };
  const provider = new MetaAdsInsightsClient({ baseUrl: `http://127.0.0.1:${address.port}/v25.0` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'meta-ads-insights', name: ConnectionName });
  const flow = new ExampleFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `meta-ads-insights-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, decodeInput(scenario.input));
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
    expect(receivedRequests).toEqual([expectedPath, expectedPath]);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}
