// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { sendProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import type { LoadedProject } from '@superdurable/connectors-sdk/projectconfig';
import { expect, it } from 'vitest';
import { newProjectConnection, type Order, type PayoutBatch, type PayoutItem } from '../../src/index.js';
import { ConnectionName, ResourceReadFlow } from '../../examples/resource-read/flow/workflow.js';
import { CancelPayoutItemFlow, CreatePayoutBatchFlow, GetPayoutBatchFlow, GetPayoutItemFlow } from '../../examples/resource-read/flow/management.js';

it('runs PayPal reads and payout operations through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const requests: string[] = [];
  const requestTimeouts: number[] = [];
  const payoutRequests: unknown[] = [];
  const header = { payout_batch_id: 'BATCH101', batch_status: 'PENDING' };
  const item = { payout_item_id: 'ITEM101', transaction_status: 'UNCLAIMED', payout_batch_id: 'BATCH101' };
  const server = createServer(async (request, response) => {
    requests.push(`${request.method} ${request.url}`);
    if (request.url === '/v1/oauth2/token') {
      if (request.headers.authorization !== 'Basic Y2xpZW50LXRlc3Q6c2VjcmV0LXRlc3Q=') { response.writeHead(401).end(); return; }
      response.writeHead(200, { 'Content-Type': 'application/json' });
      response.end(JSON.stringify({ access_token: 'short-lived-token', token_type: 'Bearer', expires_in: 3600 }));
      return;
    }
    if (request.headers.authorization !== 'Bearer short-lived-token') { response.writeHead(401).end(); return; }
    if (request.url === '/v2/checkout/orders/MISSING') { response.writeHead(404).end('{}'); return; }
    if (request.url === '/v2/checkout/orders/ORDER101') {
      response.writeHead(200, { 'Content-Type': 'application/json' });
      response.end(JSON.stringify({ id: 'ORDER101', status: 'COMPLETED' })); return;
    }
    const reply = (status: number, value: unknown) =>
      response.writeHead(status, { 'Content-Type': 'application/json' }).end(JSON.stringify(value));
    if (request.url === '/v1/payments/payouts' && request.method === 'POST') {
      const chunks: Buffer[] = [];
      for await (const chunk of request) chunks.push(Buffer.from(chunk));
      payoutRequests.push(JSON.parse(Buffer.concat(chunks).toString()) as unknown);
      if (payoutRequests.length === 1) { reply(503, {}); return; }
      reply(201, { batch_header: header }); return;
    }
    if (request.url === '/v1/payments/payouts/BATCH101?page=2') {
      reply(200, { batch_header: header, items: [item], total_pages: 2 }); return;
    }
    if (request.url === '/v1/payments/payouts-item/ITEM101') { reply(200, item); return; }
    if (request.url === '/v1/payments/payouts-item/ITEM101/cancel' && request.method === 'POST') {
      reply(200, { ...item, transaction_status: 'RETURNED' }); return;
    }
    response.writeHead(404).end();
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('PayPal fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-paypal-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const project = {
    configuration: { connections: [{ connectorId: 'paypal', connectionName: ConnectionName, provider: 'paypal',
      configuration: { baseUrl: `http://127.0.0.1:${address.port}`, timeout: '2s' } }] },
    resolveCredential: async () => ({ client_id: 'client-test', client_secret: 'secret-test' }),
  } as unknown as LoadedProject;
  const connection = newProjectConnection(project, ConnectionName, { send: request => {
    requestTimeouts.push(request.timeoutMs ?? 0);
    return sendProviderRequest(request);
  } });
  const flow = new ResourceReadFlow(connection);
  const create = new CreatePayoutBatchFlow(connection);
  const batch = new GetPayoutBatchFlow(connection);
  const lookup = new GetPayoutItemFlow(connection);
  const cancel = new CancelPayoutItemFlow(connection);
  const registry = new Registry([flow, create, batch, lookup, cancel]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const successId = `paypal-success-${randomUUID()}`;
    await client.startFlow(flow, successId, { orderId: 'ORDER101' });
    const success = await client.waitForFlow(successId, 60_000);
    expect(success.status, success.errorMessage).toBe('completed');
    expect(success.singleOutput<Order>().id).toBe('ORDER101');
    const missingId = `paypal-missing-${randomUUID()}`;
    await client.startFlow(flow, missingId, { orderId: 'MISSING' });
    const missing = await client.waitForFlow(missingId, 60_000);
    expect(missing.status).toBe('failed');
    expect(missing.errorMessage).toContain('notFound');
    const createId = `paypal-create-${randomUUID()}`;
    const recipients = [{ recipient_type: 'EMAIL', receiver: 'recipient@example.invalid', amount: { currency: 'USD', value: '1.00' } }];
    await client.startFlow(create, createId, { emailSubject: 'Test payout', items: recipients });
    const created = await client.waitForFlow(createId, 25_000);
    expect(created.status, created.errorMessage).toBe('completed');
    expect(created.singleOutput<PayoutBatch>().batch_header).toEqual(header);
    expect(payoutRequests).toHaveLength(2);
    expect(payoutRequests[0]).toEqual(payoutRequests[1]);
    expect(payoutRequests[0]).toEqual({
      sender_batch_header: { sender_batch_id: expect.any(String), email_subject: 'Test payout' }, items: recipients,
    });

    const batchId = `paypal-batch-${randomUUID()}`;
    await client.startFlow(batch, batchId, { batchId: 'BATCH101', page: 2 });
    const foundBatch = await client.waitForFlow(batchId, 25_000);
    expect(foundBatch.status, foundBatch.errorMessage).toBe('completed');
    expect(foundBatch.singleOutput<PayoutBatch>().items).toEqual([item]);

    const itemId = `paypal-item-${randomUUID()}`;
    await client.startFlow(lookup, itemId, { itemId: 'ITEM101' });
    const foundItem = await client.waitForFlow(itemId, 25_000);
    expect(foundItem.status, foundItem.errorMessage).toBe('completed');
    expect(foundItem.singleOutput<PayoutItem>()).toEqual(item);

    const cancelId = `paypal-cancel-${randomUUID()}`;
    await client.startFlow(cancel, cancelId, { itemId: 'ITEM101' });
    const canceled = await client.waitForFlow(cancelId, 25_000);
    expect(canceled.status, canceled.errorMessage).toBe('completed');
    expect(canceled.singleOutput<PayoutItem>().transaction_status).toBe('RETURNED');
    expect(requests).toEqual([
      'POST /v1/oauth2/token', 'GET /v2/checkout/orders/ORDER101', 'GET /v2/checkout/orders/MISSING',
      'POST /v1/payments/payouts', 'POST /v1/payments/payouts', 'GET /v1/payments/payouts/BATCH101?page=2',
      'GET /v1/payments/payouts-item/ITEM101', 'POST /v1/payments/payouts-item/ITEM101/cancel',
    ]);
    expect(requestTimeouts).toEqual(Array.from({ length: requests.length }, () => 2_000));
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 90_000);
