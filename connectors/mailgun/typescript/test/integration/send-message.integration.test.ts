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
import { MailgunClient, newConnection, type SentMessage } from '../../src/index.js';
import { ConnectionName, SendMessageFlow } from '../../examples/send-message/flow/workflow.js';

it('retries a refused send through Dex and returns the confirmed Mailgun ID', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to the test Dex server');
  const requests: string[] = [];
  const server = createServer((request, response) => {
    requests.push(request.method + ' ' + request.url);
    request.resume();
    response.writeHead(requests.length === 1 ? 503 : 202, { 'Content-Type': 'application/json' });
    response.end(requests.length === 1 ? '{}' : '{"id":"<queued@example.test>"}');
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Mailgun fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-mailgun-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const provider = new MailgunClient(
    { baseUrl: `http://127.0.0.1:${address.port}` },
    {
      resolve: async () => ({ apiKey: new SecretString('test-key-123') }),
    },
  );
  const flow = new SendMessageFlow(newConnection(provider, { provider: 'mailgun', name: ConnectionName }));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = 'mailgun-send-' + randomUUID();
    await client.startFlow(flow, flowId, {
      domain: 'example.test',
      sender: 'sender@example.test',
      recipient: 'recipient@example.test',
      subject: 'test',
      text: 'hello',
    });
    const result = await client.waitForFlow(flowId, 60000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<SentMessage>()).toEqual({ id: '<queued@example.test>' });
    expect(requests).toEqual(['POST /v3/example.test/messages', 'POST /v3/example.test/messages']);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 90_000);
