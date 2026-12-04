// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { syntheticMerchantKey } from '../synthetic-key.js';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { sendProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { expect, it } from 'vitest';
import { LianlianpayClient } from '../../src/client.js';
import { newConnection, type Credentials } from '../../src/index.js';
import { ConnectionName, LianlianpayInspectionFlow } from '../../examples/basic/flow.js';

it('retries a provider 503 and persists the result through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  let attempts = 0;
  const server = createServer((request, response) => {
    attempts++;
    if (request.headers['signature-data'] !== 'm7f7/BIEwwffjgoQ5gYcRbd4pOyeLpAs/H/acWbUuh+JDC3JjR57cEH6w9/HVL+xANTZOrYKYDjUOyZnZ8X9tPfELtDScbaJDK8UPi+zfQNQrDG6dDu43omWZBihY1ynFQ5uyuQHDB95u6+drRMz2LBPjkJr+xsrsGdgjeY3rpE=') { response.writeHead(400).end(); return; }
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ ret_code: '0000', txn_seqno: 'ORD<&>123', txn_status: 'SUCCESS' }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Lianlianpay fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-lianlianpay-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { merchantId: '2020042200284052', privateKey: new SecretString(syntheticMerchantKey()) };
  const provider = new LianlianpayClient({}, { resolve: async () => credentials }, { send: request => sendProviderRequest({ ...request, url: `http://127.0.0.1:${address.port}/query/mch/v1/accp/txn/order-query`, addressPolicy: 'privateNetworkHTTP' }) });
  const connection = newConnection(provider, { provider: 'lianlianpay', name: ConnectionName });
  const flow = new LianlianpayInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `lianlianpay-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { merchantOrderId: 'ORD<&>123' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual({ merchantOrderId: 'ORD<&>123', status: 'SUCCESS' });
    expect(attempts).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
