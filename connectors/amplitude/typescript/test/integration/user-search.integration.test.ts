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
import { AmplitudeClient } from '../../src/client.js';
import { newConnection, type UserSearchPage, type Credentials, type Connection } from '../../src/index.js';
import { ConnectionName, UserSearchFlow } from '../../examples/user-search/flow.js';
import {
  GetActiveUserCountsFlow, GetUserActivityFlow, IdentifyUserFlow, QueryChartFlow, TrackEventFlow, UnsetUserPropertyFlow,
} from '../../examples/user-search/operations.js';

it('retries a provider 503 and persists the worker through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const user = 'example-user';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== `Basic ${Buffer.from('sample-amplitude-api-key:sample-amplitude-secret-key').toString('base64')}`) { response.writeHead(401).end(); return; }
    if (!request.url || new URL(request.url, 'http://localhost').pathname !== '/api/2/usersearch' || new URL(request.url, 'http://localhost').searchParams.get('user') !== user) { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
      matches: [{ user_id: 'example-user', amplitude_id: 12345 }], type: 'match_user_or_device_id',
    }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Amplitude fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-amplitude-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiKey: new SecretString('sample-amplitude-api-key'), secretKey: new SecretString('sample-amplitude-secret-key') };
  const provider = new AmplitudeClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'amplitude', name: ConnectionName });
  const flow = new UserSearchFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `amplitude-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { user });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<UserSearchPage>().user).toBe(user);
    expect(result.singleOutput<UserSearchPage>().userIDs).toEqual(['example-user']);
    expect(attempts).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);

function testOperation<Input>(
  createFlow: (connection: Connection) => Flow<Input>, input: Input, path: string,
  response: object, output: object, retryEvent = false,
): void {
  it(`runs the ${path} operation on real Dex`, async () => {
    const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
    if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
    const requests: string[] = [];
    const credentials = {
      apiKey: new SecretString('sample-amplitude-api-key'), secretKey: new SecretString('sample-amplitude-secret-key'),
    };
    const provider = new AmplitudeClient({ baseUrl: 'http://127.0.0.1:12345' }, { resolve: async () => credentials }, {
      send: async request => {
        expect(new URL(request.url).pathname).toBe(path);
        requests.push(Buffer.from(request.body ?? []).toString());
        return {
          status: retryEvent && requests.length === 1 ? 503 : 200,
          headers: {},
          body: Buffer.from(JSON.stringify(response)),
        };
      },
    });
    const flow = createFlow(newConnection(provider, { provider: 'amplitude', name: ConnectionName }));
    const registry = new Registry([flow]);
    const directory = await mkdtemp(join(tmpdir(), 'dex-amplitude-ts-integration-'));
    const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    const worker = new Worker(registry, cache, { serverAddress });
    const client = new Client(registry, cache, { serverAddress });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30_000 });
      const flowId = `amplitude-typescript-${randomUUID()}`;
      await client.startFlow(flow, flowId, input);
      const result = await client.waitForFlow(flowId, 60_000);
      expect(result.status, result.errorMessage).toBe('completed');
      if (retryEvent) {
        expect(requests).toHaveLength(2);
        expect(requests[0]).toBe(requests[1]);
        const actual = result.singleOutput<{ insertID: string }>();
        expect(actual.insertID).not.toBe('');
        expect(actual).toEqual({ ...output, insertID: actual.insertID });
      } else {
        expect(requests).toHaveLength(1);
        expect(result.singleOutput<unknown>()).toEqual(output);
      }
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
    }
  }, 120_000);
}

testOperation(connection => new QueryChartFlow(connection), { chartID: 'chart1' }, '/api/3/chart/chart1/query',
  { data: { series: [[8]] } }, { chartID: 'chart1', dataJSON: '{"series":[[8]]}' });
testOperation(connection => new GetActiveUserCountsFlow(connection), { startDate: '20261101', endDate: '20261101' }, '/api/2/users',
  { data: { xValues: ['2026-11-01'], series: [[8]] } },
  { startDate: '20261101', endDate: '20261101', metric: 'active', intervalDays: 1, dates: ['2026-11-01'], series: [[8]] });
testOperation(connection => new GetUserActivityFlow(connection), { amplitudeID: '123' }, '/api/2/useractivity',
  { userData: { user_id: 'example-user', num_events: 2 }, events: [{ event_type: 'view' }] },
  { amplitudeID: '123', userID: 'example-user', eventCount: 2, sessionCount: 0, returnedEvents: 1, eventTypes: ['view'] });
testOperation(connection => new TrackEventFlow(connection), { userID: 'example-user', eventType: 'view' }, '/2/httpapi',
  { code: 200, events_ingested: 1 }, { userID: 'example-user', eventType: 'view' }, true);
testOperation(connection => new IdentifyUserFlow(connection), { userID: 'example-user', propertyName: 'plan', propertyValue: 'pro' }, '/identify',
  { code: 200 }, { userID: 'example-user', propertyName: 'plan' });
testOperation(connection => new UnsetUserPropertyFlow(connection), { userID: 'example-user', propertyName: 'oldPlan' }, '/identify',
  { code: 200 }, { userID: 'example-user', propertyName: 'oldPlan' });
