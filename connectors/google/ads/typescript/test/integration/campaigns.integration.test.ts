// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { AdsClient, newConnection, type CampaignMutationResult, type CampaignPage, type CampaignRow } from '../../src/index.js';
import {
  CreateCampaignFlow, GetCampaignFlow, ListCampaignsFlow, RemoveCampaignFlow, UpdateCampaignStatusFlow,
} from '../../examples/customers/campaigns.js';

it('persists campaign operations and retries a rejected create through real Dex', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const customerId = '1234567890';
  const managerCustomerId = '9876543210';
  const campaignId = '42';
  const resourceName = `customers/${customerId}/campaigns/${campaignId}`;
  const campaignBudget = `customers/${customerId}/campaignBudgets/7`;
  const attempts: string[] = [];
  const creates: unknown[] = [];
  const provider = new AdsClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ oauthClientId: 'synthetic-client', oauthClientSecret: new SecretString('synthetic-secret'),
      accessToken: new SecretString('synthetic-google-ads-token'), refreshToken: new SecretString('synthetic-refresh') }),
  }, {
    send: async request => {
      expect(request.method).toBe('POST');
      expect(request.headers?.authorization ?? request.headers?.Authorization).toBe('Bearer synthetic-google-ads-token');
      expect(request.headers?.['login-customer-id']).toBe(managerCustomerId);
      const document = JSON.parse(Buffer.from(request.body ?? []).toString('utf8'));
      const reply = (status: number, value?: object) => ({ status, headers: {}, body: Buffer.from(value ? JSON.stringify(value) : '') });
      if (request.url.endsWith('/googleAds:search')) {
        if ('pageToken' in document) {
          expect(document.query).toContain('segments.date DURING LAST_7_DAYS');
          attempts.push('list');
        } else {
          expect(document.query).toMatch(/campaign.id = 42$/);
          attempts.push('get');
        }
        return reply(200, { results: [{ campaign: { resourceName, id: campaignId, status: 'PAUSED' } }] });
      }
      expect(request.url).toMatch(/\/campaigns:mutate$/);
      expect(document.operations).toHaveLength(1);
      const [operation] = document.operations;
      if (operation.create) {
        expect(operation.create.status).toBe('PAUSED');
        expect(operation.create.campaignBudget).toBe(campaignBudget);
        creates.push(operation);
        attempts.push('create');
        if (creates.length === 1) return reply(503);
      } else if (operation.update) {
        expect(operation).toEqual({ updateMask: 'status', update: { resourceName, status: 'PAUSED' } });
        attempts.push('update');
      } else {
        expect(operation).toEqual({ remove: resourceName });
        attempts.push('remove');
      }
      return reply(200, { results: [{ resourceName }] });
    },
  });

  const connection = newConnection(provider, { provider: 'google-ads', name: 'google-ads' });
  const create = new CreateCampaignFlow(connection);
  const list = new ListCampaignsFlow(connection);
  const get = new GetCampaignFlow(connection);
  const update = new UpdateCampaignStatusFlow(connection);
  const remove = new RemoveCampaignFlow(connection);
  const registry = new Registry([create, list, get, update, remove]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-google-ads-campaigns-'));
  const cache = openBlobCache({ directory, maxBytes: 1 << 24 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  const prefix = `google-ads-ts-${randomUUID()}`;
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const ids = { customerId, managerCustomerId, campaignId };
    const created = await run(create, { customerId, managerCustomerId, name: 'Example', campaignBudget,
      containsEuPoliticalAdvertising: 'DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING' }, 'create');
    const listed = await run(list, { customerId, managerCustomerId, dateRange: 'LAST_7_DAYS' }, 'list');
    const found = await run(get, ids, 'get');
    const updated = await run(update, { ...ids, status: 'PAUSED' }, 'update');
    const removed = await run(remove, ids, 'remove');
    for (const result of [created, updated, removed])
      expect(result.singleOutput<CampaignMutationResult>().resourceName).toBe(resourceName);
    expect(listed.singleOutput<CampaignPage>().rows?.[0]?.campaign.resourceName).toBe(resourceName);
    expect(found.singleOutput<CampaignRow>().campaign.resourceName).toBe(resourceName);
    expect(attempts).toEqual(['create', 'create', 'list', 'get', 'update', 'remove']);
    expect(creates[0]).toEqual(creates[1]);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function run<Input>(flow: Flow<Input>, input: Input, suffix: string) {
    const flowId = `${prefix}-${suffix}`;
    await client.startFlow(flow, flowId, input);
    const result = await client.waitForFlow(flowId, 45_000);
    expect(result.status, result.errorMessage).toBe('completed');
    return result;
  }
}, 120_000);
