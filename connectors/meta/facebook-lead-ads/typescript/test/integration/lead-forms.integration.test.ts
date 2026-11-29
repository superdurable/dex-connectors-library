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
import { FacebookLeadAdsClient } from '../../src/client.js';
import { newConnection, type LeadFormsPage, type LeadMetadata } from '../../src/index.js';
import { ConnectionName, LeadFormsFlow } from '../../examples/lead-forms/flow.js';

import { FacebookLeadInspectionFlow } from '../../examples/lead-forms/lead-inspection.js';

it('retries a transient Graph error and persists the form page through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const cursor = '界'.repeat(1365) + 'a';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer synthetic-page-token') { response.writeHead(401).end(); return; }
    const url = new URL(request.url ?? '/', 'http://localhost');
    if (url.pathname === '/v25.0/321' && url.searchParams.toString() === 'fields=id%2Ccreated_time%2Cform_id%2Cad_id') {
      response.writeHead(200).end(JSON.stringify({ ID:'321', FORM_ID:'123',AD_ID:null,CREATED_TIME:'2026-11-01',field_data:[{name:'ignored'}]}));
      return;
    }
    if (url.pathname !== '/v25.0/123456789/leadgen_forms' || url.searchParams.get('after') !== cursor ||
        url.searchParams.get('fields') !== 'id,name,status' || url.searchParams.get('limit') !== '100') { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(400).end('{"ERROR":{"IS_TRANSIENT":true}}'); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ data: [{ id: '241234567890123', name: 'Contact request', status: 'ACTIVE' }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Facebook Lead Ads fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-facebook-lead-ads-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new FacebookLeadAdsClient({ baseUrl: `http://127.0.0.1:${address.port}/v25.0` }, {
    resolve: async () => ({ pageAccessToken: new SecretString('synthetic-page-token') }),
  });
  const connection = newConnection(provider, { provider: 'facebook-lead-ads', name: ConnectionName });
  const flow = new LeadFormsFlow(connection);
  const inspection = new FacebookLeadInspectionFlow(connection);
  const registry = new Registry([flow, inspection]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `facebook-lead-ads-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { pageId: '123456789', after: cursor });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<LeadFormsPage>().forms?.[0]?.id).toBe('241234567890123');
    expect(attempts).toBe(2);
    const inspectionId = `inspect-lead-ts-${randomUUID()}`;
    await client.startFlow(inspection, inspectionId, {leadId:'321'});
    const inspected = await client.waitForFlow(inspectionId, 30_000);
    expect(inspected.status, inspected.errorMessage).toBe('completed');
    expect(inspected.singleOutput<LeadMetadata>()).toEqual({ id:'321',formId:'123',adId:'',createdTime:'2026-11-01' });
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
