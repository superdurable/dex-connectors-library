// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { GeneratedMock, getMessageRetry, getMessageDeliveredText } from '../../src/mock.js';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import type { ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { TwilioClient, newConnection, type DeletedMessage, type MessagePage } from '../../src/index.js';
import { ConnectionName, TextMessageDeliveryFlow } from './flow.js';
import { MessageListFlow, MessageMaintenanceFlow } from './maintenance.js';

/** Verify the checked-in Flow over real Dex Worker, Client, and retry boundaries. */
export async function verifyTextMessageDelivery(serverAddress: string): Promise<void> {
  const mock = new GeneratedMock(ConnectionName);
  const flow = new TextMessageDeliveryFlow(mock.connection());
  const accountSid = 'AC' + '0'.repeat(32);
  const sid = 'SM' + 'fedcba9876543210'.repeat(2);
  const reference = { provider: 'twilio', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { authMethodId: 'auth-token' as const, authToken: new SecretString('inert-twilio-token') }]]);
  const requests: ProviderRequest[] = [];
  let redactions = 0;
  let deletions = 0;
  const resource = {
    sid, account_sid: accountSid, from: '+14155550100', to: '+14155550123', status: 'queued',
    direction: 'outbound-api', body: 'private fixture body',
  };
  const provider = new TwilioClient({ accountSid, endpoint: 'http://127.0.0.1:24209/2010-04-01' }, credentials, {
    send: async request => {
      requests.push(request);
      if (request.method === 'GET') {
        return { status: 200, headers: {}, body: Buffer.from(JSON.stringify({ messages: [resource], page: 0, page_size: 3 })) };
      }
      if (request.method === 'DELETE') {
        deletions += 1;
        return { status: 404, headers: {}, body: Buffer.from(deletions === 1 ? '{}' : '{"code":20404}') };
      }
      redactions += 1;
      const body = redactions === 1 ? { ...resource, sid: 'SM' + '0'.repeat(32) } : resource;
      return { status: 200, headers: {}, body: Buffer.from(JSON.stringify(body)) };
    },
  });
  const connection = newConnection(provider, ConnectionName);
  const listing = new MessageListFlow(connection);
  const maintenance = new MessageMaintenanceFlow(connection);
  const registry = new Registry([flow, listing, maintenance]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-twilio-message-'));
  const blobCache = openBlobCache({ directory, maxBytes: 1 << 30 });
  const worker = new Worker(registry, blobCache, { serverAddress });
  const client = new Client(registry, blobCache, { serverAddress });
  try {
    await worker.start(); await worker.waitPullRegistered({ timeoutMs: 10_000 });
    const flowId = `twilio-message-${randomUUID()}`;
    mock.getMessage().forFlow(flowId).respond(getMessageRetry({ kind: 'RATE_LIMIT', provider: 'twilio', operation: 'getMessage', message: 'rate limited' }, 10), getMessageDeliveredText());
    await client.startFlow(flow, flowId, { to: '+14155550123', body: 'Ready for pickup.' });
    const result = await client.waitForFlow(flowId, 30_000);
    assert.equal(result.status, 'completed', result.errorMessage);
    assert.equal(result.singleOutput<{ status: string }>().status, 'delivered');
    assert.equal(mock.sendMessage().calls().length, 1);
    assert.equal(mock.getMessage().calls().length, 2);
    mock.assertNoFailures();

    const listId = `twilio-message-list-${randomUUID()}`;
    await client.startFlow(listing, listId, { to: '+14155550123', pageSize: 3 });
    const listed = await client.waitForFlow(listId, 30_000);
    assert.equal(listed.status, 'completed', listed.errorMessage);
    const page = listed.singleOutput<MessagePage>();
    assert.equal(page.messages?.[0]?.sid, sid);
    assert.equal(page.messages?.[0] && 'body' in page.messages[0], false);
    assert.equal(new URL(requests[0]!.url).searchParams.get('To'), '+14155550123');
    assert.equal(new URL(requests[0]!.url).searchParams.get('PageSize'), '3');

    const maintenanceId = `twilio-message-maintenance-${randomUUID()}`;
    await client.startFlow(maintenance, maintenanceId, { messageSid: sid });
    const deleted = await client.waitForFlow(maintenanceId, 30_000);
    assert.equal(deleted.status, 'completed', deleted.errorMessage);
    assert.equal(deleted.singleOutput<DeletedMessage>().messageSid, sid);
    assert.deepEqual(requests.map(request => request.method), ['GET', 'POST', 'POST', 'DELETE', 'DELETE']);
    for (const request of requests.slice(1)) {
      assert.equal(new URL(request.url).pathname, `/2010-04-01/Accounts/${accountSid}/Messages/${sid}.json`);
      if (request.method === 'POST') assert.equal(Buffer.from(request.body ?? []).toString(), 'Body=');
    }
  } finally { await client.close(); await worker.close(); blobCache.close(); await rm(directory, { recursive: true, force: true }); }
}

if (process.argv[1]?.endsWith('/integration.ts')) verifyTextMessageDelivery(process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801').catch(error => { console.error(error); process.exitCode = 1; });
