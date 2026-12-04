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
import { MixpanelClient, exactIntegerJSONCodec, newConnection, type QueriedProfiles, type SavedCohorts, type ExportedEvents } from '../../src/index.js';
import { ExportEventsFlow } from '../../examples/event-export/flow.js';
import { ProfileQueryFlow } from '../../examples/profile-query/flow.js';
import { SavedCohortsFlow } from '../../examples/saved-cohorts/flow.js';

it('retries both Mixpanel queries and persists the provider identities exactly', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex server');
  const requests: { url: string; body: string; contentType?: string }[] = [];
  const server = createServer(async (request, response) => {
    const url = request.url ?? '';
    const chunks: Buffer[] = [];
    for await (const chunk of request) chunks.push(Buffer.from(chunk));
    const contentType = request.headers['content-type'];
    requests.push({ url, body: Buffer.concat(chunks).toString(), ...(contentType ? { contentType } : {}) });
    if (request.method === 'GET' && url === '/api/2.0/export?from_date=2026-10-28&limit=1&project_id=12345&to_date=2026-10-28' && request.headers.authorization === 'Basic dXNlcjpzZWNyZXQ=') {
      response.writeHead(200).end('{"event":"login","properties":{"time":9223372036854775807,"private":"omit"}}\n');
      return;
    }
    if (request.method !== 'POST' || request.headers.authorization !== 'Basic dXNlcjpzZWNyZXQ=') {
      response.writeHead(401).end();
      return;
    }
    if (requests.filter(item => item.url === url).length === 1) {
      response.writeHead(503).end();
      return;
    }
    response.writeHead(200, { 'Content-Type': 'application/json' });
    response.end(url.includes('/engage?')
      ? '{"status":"ok","results":[{"$distinct_id":1.2300e+20,"$properties":{"private":"omit"}}]}'
      : '[{"id":9223372036854775807,"name":"Signup","count":4},{"id":2,"name":"Other"}]');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Mixpanel fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-mixpanel-queries-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new MixpanelClient({ projectId: 12345, exportBaseUrl: `http://127.0.0.1:${address.port}/api/2.0`, queryBaseUrl: `http://127.0.0.1:${address.port}/api/query` }, {
    resolve: async () => ({ serviceAccountUsername: new SecretString('user'), serviceAccountSecret: new SecretString('secret') }),
  });
  const connection = newConnection(provider, {provider: 'mixpanel', name: 'mixpanel'});
  const profile = new ProfileQueryFlow(connection);
  const cohorts = new SavedCohortsFlow(connection);
  const exported = new ExportEventsFlow(connection);
  const registry = new Registry([profile, cohorts, exported]);
  const worker = new Worker(registry, cache, {serverAddress});
  const client = new Client(registry, cache, {serverAddress});
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const profileID = `profile-${randomUUID()}`;
    const cohortID = `cohort-${randomUUID()}`;
    await client.startFlow(profile, profileID, {distinctID: 'member +&*~'});
    await client.startFlow(cohorts, cohortID, {limit: 1});
    const [profileResult, cohortResult] = await Promise.all([client.waitForFlow(profileID, 30_000), client.waitForFlow(cohortID, 30_000)]);
    expect(profileResult.singleOutput<QueriedProfiles>()).toEqual({distinctIDs: ['1.2300e+20']});
    expect(JSON.stringify(cohortResult.singleOutput(exactIntegerJSONCodec<SavedCohorts>()))).toBe('{"cohorts":[{"id":9223372036854775807,"name":"Signup","count":4}]}');
    const exportID = `event-export-${randomUUID()}`;
    await client.startFlow(exported, exportID, { fromDate: '2026-10-28', toDate: '2026-10-28', limit: 1 });
    const exportResult = await client.waitForFlow(exportID, 30_000);
    const event = exportResult.singleOutput(exactIntegerJSONCodec<ExportedEvents>()).events?.[0];
    expect(JSON.stringify(event?.time)).toBe('9223372036854775807');
    expect(event?.event).toBe('login');
    const profileRequest = { url: '/api/query/engage?project_id=12345', body: 'distinct_id=member+%2B%26%2A~', contentType: 'application/x-www-form-urlencoded' };
    const cohortRequest = { url: '/api/query/cohorts/list?project_id=12345', body: '' };
    expect(requests.filter(request => request.url === profileRequest.url)).toEqual([profileRequest, profileRequest]);
    expect(requests.filter(request => request.url === cohortRequest.url)).toEqual([cohortRequest, cohortRequest]);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, {recursive: true, force: true});
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 60_000);
