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
import {
  ChargebeeClient,
  newConnection,
  exactIntegerJSONCodec,
  parseExactIntegerJSON,
} from '@superdurable/connector-chargebee';
import { expect, it } from 'vitest';
import { InspectSubscriptionFlow } from '../../examples/billing-catalog/subscription.js';
import { InspectCustomerFlow } from '../../examples/billing-catalog/customer.js';
import { InspectInvoiceFlow } from '../../examples/billing-catalog/invoice.js';
import { InspectEventFlow } from '../../examples/billing-catalog/event.js';

const resources = [
  {
    resource: 'subscription',
    Flow: InspectSubscriptionFlow,
    detail: '"currency_code":"USD","status":"active"',
    output: '"currencyCode":"USD","status":"active"',
  },
  {
    resource: 'customer',
    Flow: InspectCustomerFlow,
    detail: '"email":"owner@example.com"',
    output: '"email":"owner@example.com"',
  },
  {
    resource: 'invoice',
    Flow: InspectInvoiceFlow,
    detail: '"currency_code":"USD","status":"paid","total":-9223372036854775808',
    output: '"currencyCode":"USD","status":"paid","total":-9223372036854775808',
  },
  {
    resource: 'event',
    Flow: InspectEventFlow,
    detail: '"event_type":"invoice_generated","occurred_at":9223372036854775807',
    output: '"eventType":"invoice_generated","occurredAt":9223372036854775807',
  },
];
it.each(resources)(
  'retries and inspects one $resource with exact result values',
  async ({ resource, Flow, detail, output }) => {
    const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
    if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS');
    const path = '/api/' + resource + 's',
      requests: string[] = [];
    const provider = createServer((request, reply) => {
      requests.push(request.url ?? '');
      if (
        request.headers.authorization !== 'Basic c2FtcGxlLWNoYXJnZWJlZS1hcGktdG9rZW46' ||
        request.method !== 'GET'
      ) {
        reply.writeHead(401).end();
        return;
      }
      if (requests.length === 1) {
        reply.writeHead(503).end();
        return;
      }
      const row = `{"${resource}":{"id":"example-1",${detail},"billing_address":"excluded"}}`;
      if (request.url === path + '?limit=1&offset=next+%2B~') {
        reply.end(`{"list":[${row}],"next_offset":"later"}`);
        return;
      }
      if (request.url === path + '?offset=reflected') {
        reply.end('{"list":[],"next_offset":"sample-chargebee-api-token"}');
        return;
      }
      if (request.url === path) {
        reply.end('{"list":[]}');
        return;
      }
      if (request.url === path + '/example-1') {
        reply.end(row);
        return;
      }
      reply.writeHead(404).end();
    });
    provider.listen(0, '127.0.0.1');
    await once(provider, 'listening');
    const bound = provider.address();
    if (!bound || typeof bound === 'string') throw new Error('fixture unavailable');
    const directory = await mkdtemp(join(tmpdir(), 'chargebee-catalog-'));
    const cache = openBlobCache({ directory, maxBytes: 1 << 25 });
    const api = new ChargebeeClient(
      { baseUrl: `http://127.0.0.1:${bound.port}/api` },
      { resolve: async () => ({ apiKey: new SecretString('sample-chargebee-api-token') }) },
    );
    const flow = new Flow(newConnection(api, { provider: 'chargebee', name: 'chargebee' }));
    const registry = new Registry([flow]);
    const client = new Client(registry, cache, { serverAddress: address });
    const worker = new Worker(registry, cache, { serverAddress: address });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30000 });
      const id = 'chargebee-ts-' + randomUUID();
      await client.startFlow(flow, id, { limit: 1, offset: 'next +~' });
      const result = await client.waitForFlow(id, 40000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput(exactIntegerJSONCodec())).toEqual(
        parseExactIntegerJSON(`{"id":"example-1",${output}}`),
      );
      expect(requests).toEqual([
        path + '?limit=1&offset=next+%2B~',
        path + '?limit=1&offset=next+%2B~',
        path + '/example-1',
      ]);
      const emptyId = 'chargebee-ts-empty-' + randomUUID();
      await client.startFlow(flow, emptyId, {});
      const empty = await client.waitForFlow(emptyId, 40000);
      expect(empty.status, empty.errorMessage).toBe('completed');
      expect(requests.slice(3)).toEqual([path]);
      const rejectedId = 'chargebee-rejected-' + randomUUID();
      await client.startFlow(flow, rejectedId, { offset: 'reflected' });
      const rejected = await client.waitForFlow(rejectedId, 40000);
      expect(rejected.status).toBe('failed');
      expect(rejected.errorMessage).toContain('defect');
      expect(rejected.errorMessage).not.toContain('sample-chargebee-api-token');
      expect(requests).toHaveLength(5);
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
      await new Promise<void>((resolve) => provider.close(() => resolve()));
    }
  },
  120000,
);
