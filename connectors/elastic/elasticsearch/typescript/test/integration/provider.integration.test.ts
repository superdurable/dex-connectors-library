// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { expect, it } from 'vitest';
import { readFile } from 'node:fs/promises';
import { SecretString } from '@superdurable/connectors-sdk';
import type { ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import {
  CreateDocumentInputSchema,
  GetDocumentInputSchema,
  IndexNameInputSchema,
  ListIndicesInputSchema,
  UpdateDocumentInputSchema,
  ElasticsearchClient,
  newConnection,
  type Connection,
  type Operations,
} from '../../src/index.js';
import { CreateIndexFlow } from '../../examples/provider-operations/create-index-flow.js';
import { DeleteIndexFlow } from '../../examples/provider-operations/delete-index-flow.js';
import { GetIndexFlow } from '../../examples/provider-operations/get-index-flow.js';
import { ListIndicesFlow } from '../../examples/provider-operations/list-indices-flow.js';
import { GetDocumentFlow } from '../../examples/provider-operations/get-document-flow.js';
import { CreateDocumentFlow } from '../../examples/provider-operations/create-document-flow.js';
import { UpdateDocumentFlow } from '../../examples/provider-operations/update-document-flow.js';

import type { Scenario } from '../../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = JSON.parse(
  await readFile(
    new URL('../../../../../../conformance/connectors/elastic/elasticsearch/scenarios.json', import.meta.url),
    'utf8',
  ),
).scenarios as Scenario[];
verifyFlow('createIndex-present', (c) => new CreateIndexFlow(c), IndexNameInputSchema);
verifyFlow('deleteIndex-absent', (c) => new DeleteIndexFlow(c), IndexNameInputSchema);
verifyFlow('getIndex-found', (c) => new GetIndexFlow(c), IndexNameInputSchema);
verifyFlow('listIndices-found', (c) => new ListIndicesFlow(c), ListIndicesInputSchema.transform((): Record<string,never> => ({})));
verifyFlow('getDocument-found', (c) => new GetDocumentFlow(c), GetDocumentInputSchema);
verifyFlow('createDocument-created', (c) => new CreateDocumentFlow(c), CreateDocumentInputSchema.transform(value => ({...value,title: (value.source as {title:string}).title})));
verifyFlow('updateDocument-updated', (c) => new UpdateDocumentFlow(c), UpdateDocumentInputSchema.transform(value => ({...value,title: (value.fields as {title:string}).title})));

function verifyFlow<I>(
  name: string,
  buildFlow: (connection: Connection<Operations>) => import('@superdurable/dex').Flow<I>,
  inputSchema: { parse(value: unknown): I },
) {
  it(
    'retries a 503 and completes ' + name,
    async () => {
      const scenario = scenarios.find((entry) => entry.name === name)!;
      const recorded = scenario.exchanges[0]!;
      const attempts: Uint8Array[] = [];
      const ref = { provider: 'elasticsearch', name: 'elasticsearch' };
      const send = async (request: ProviderRequest) => {
        const url = new URL(request.url);
        expect(request.method).toBe(recorded.method);
        expect(url.pathname).toBe(recorded.path);
        expect(Object.fromEntries(url.searchParams)).toEqual(
          Object.fromEntries(Object.entries(recorded.query ?? {}).map(([k, v]) => [k, v[0]])),
        );
        expect(request.headers?.Authorization).toBe(recorded.requestHeaders?.Authorization?.[0]);
        expect(request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined).toEqual(
          recorded.requestBody,
        );
        attempts.push(request.body ?? new Uint8Array());
        return {
          status: attempts.length === 1 ? 503 : recorded.status!,
          headers: {},
          body: Buffer.from(recorded.body ?? ''),
        };
      };
      const connection = newConnection(
        new ElasticsearchClient(
          { clusterUrl: 'http://127.0.0.1:12345' },
          { resolve: async () => ({ username: 'dex_reader', password: new SecretString('fake-password') }) },
          { send },
        ),
        ref,
      );
      const flow = buildFlow(connection);
      const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
      if (!address) throw new Error('DEX_FLOW_SERVICE_ADDRESS is required');
      const directory = await mkdtemp(join(tmpdir(), 'dex-elasticsearch-provider-'));
      const cache = openBlobCache({ directory, maxBytes: 1 << 24 });
      const registry = new Registry([flow]);
      const worker = new Worker(registry, cache, { serverAddress: address });
      const client = new Client(registry, cache, { serverAddress: address });
      try {
        await worker.start();
        await worker.waitPullRegistered({ timeoutMs: 30000 });
        const id = 'es-' + randomUUID();
        await client.startFlow(flow, id, inputSchema.parse(scenario.input));
        const result = await client.waitForFlow(id, 30000);
        expect(result.status, result.errorMessage).toBe('completed');
        expect(result.singleOutput()).toEqual(scenario.expected.output);
        expect(attempts).toHaveLength(2);
        expect(attempts[0]).toEqual(attempts[1]);
      } finally {
        await client.close();
        await worker.close();
        cache.close();
        await rm(directory, { recursive: true, force: true });
      }
    },
    60000,
  );
}
