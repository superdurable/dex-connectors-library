// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import {
  CustomerioClient,
  newConnection,
  type CustomerLookupPage,
  type Credentials,
} from '@superdurable/connector-customerio';
import { GetCampaignFlow } from '../../examples/customer-lookup/get-campaign.js';
import { ListCampaignsFlow } from '../../examples/customer-lookup/list-campaigns.js';
import { GetCampaignMetricsFlow } from '../../examples/customer-lookup/get-campaign-metrics.js';
import { ConnectionName, CustomerLookupFlow } from '../../examples/customer-lookup/flow.js';

it('retries a provider 503 and persists the worker through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const email = 'person@example.com';
  let attempts = 0;
  const metricsQueries: Record<string, string>[] = [];
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer sample-customerio-private-key') {
      response.writeHead(401).end();
      return;
    }
    const url = new URL(request.url ?? '', 'http://localhost');
    const campaign = { id: 5, name: 'Welcome', active: true, state: 'running' };
    if (url.pathname === '/v1/campaigns' || url.pathname === '/v1/campaigns/5') {
      response
        .writeHead(200)
        .end(JSON.stringify(url.pathname === '/v1/campaigns' ? { campaigns: [campaign] } : { campaign }));
      return;
    }
    if (url.pathname === '/v1/campaigns/5/metrics') {
      metricsQueries.push(Object.fromEntries(url.searchParams));
      if (metricsQueries.length === 1) response.writeHead(503).end();
      else response.writeHead(200).end(JSON.stringify({ metric: { series: { Sent: [0, 7] } } }));
      return;
    }
    if (
      !request.url ||
      new URL(request.url, 'http://localhost').pathname !== '/v1/customers' ||
      new URL(request.url, 'http://localhost').searchParams.get('email') !== email
    ) {
      response.writeHead(404).end();
      return;
    }
    attempts++;
    if (attempts === 1) {
      response.writeHead(503).end();
      return;
    }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(
      JSON.stringify({
        results: [{ cio_id: 'a3000001', email: 'person@example.com', id: 2 }],
      }),
    );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Customerio fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-customerio-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { privateKey: new SecretString('sample-customerio-private-key') };
  const provider = new CustomerioClient(
    { baseUrl: `http://127.0.0.1:${address.port}` },
    {
      resolve: async () => credentials,
    },
  );
  const connection = newConnection(provider, { provider: 'customerio', name: ConnectionName });
  const flow = new CustomerLookupFlow(connection);
  const detail = new GetCampaignFlow(connection);
  const listing = new ListCampaignsFlow(connection);
  const metrics = new GetCampaignMetricsFlow(connection);
  const registry = new Registry([flow, detail, listing, metrics]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `customerio-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { email });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<CustomerLookupPage>().email).toBe(email);
    expect(result.singleOutput<CustomerLookupPage>().customerIDs).toEqual(['a3000001']);
    expect(attempts).toBe(2);
    const campaign = { id: 5, name: 'Welcome', active: true, state: 'running' };
    const detailId = 'cio-detail-' + randomUUID();
    await client.startFlow(detail, detailId, { campaignId: 5 });
    const details = await client.waitForFlow(detailId, 60_000);
    expect(details.status, details.errorMessage).toBe('completed');
    expect(details.singleOutput()).toEqual(campaign);
    const listId = 'cio-list-' + randomUUID();
    await client.startFlow(listing, listId, {});
    const list = await client.waitForFlow(listId, 60_000);
    expect(list.status, list.errorMessage).toBe('completed');
    expect(list.singleOutput()).toEqual({ campaigns: [campaign] });
    const metricsId = 'cio-metrics-' + randomUUID();
    await client.startFlow(metrics, metricsId, {
      campaignId: 5,
      startUnix: 10,
      endUnix: 20,
      resolution: 'days',
    });
    const report = await client.waitForFlow(metricsId, 60_000);
    expect(report.status, report.errorMessage).toBe('completed');
    expect(report.singleOutput()).toEqual({ campaignId: 5, series: { Sent: [0, 7] } });
    const window = { end: '20', res: 'days', start: '10', version: '2' };
    expect(metricsQueries).toEqual([window, window]);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);
