// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { newProjectConnection, type ArticlePage } from '../../src/index.js';
import { ConnectionName, PublisherHeadlinesFlow } from './flow.js';

async function verifyPublisherHeadlines(): Promise<void> {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS || '127.0.0.1:8801';
  const paths: string[] = [];
  const server = createServer((request, response) => {
    const url = new URL(request.url ?? '/', 'http://localhost');
    paths.push(url.pathname);
    if (request.headers['x-api-key'] !== 'fixture-key') { response.writeHead(401).end(); return; }
    if (url.pathname === '/v2/top-headlines/sources') {
      if (url.searchParams.get('country') === 'de') {
        response.writeHead(200).end(JSON.stringify({ status: 'ok', sources: [] })); return;
      }
      if (url.searchParams.size !== 2 || url.searchParams.get('language') !== 'en' || url.searchParams.get('category') !== 'technology') {
        response.writeHead(400).end(); return;
      }
      if (paths.length === 1) { response.writeHead(503).end(); return; }
      response.writeHead(200).end(JSON.stringify({ status: 'ok', sources: [{ id: 'paper-a' }, { id: 'paper-b' }] })); return;
    }
    if (url.pathname !== '/v2/top-headlines' || url.searchParams.size !== 1 || url.searchParams.get('sources') !== 'paper-a,paper-b') {
      response.writeHead(400).end(); return;
    }
    if (paths.length === 3) { response.writeHead(503).end(); return; }
    response.writeHead(200).end(JSON.stringify({ status: 'ok', totalResults: 21, articles: [{ title: 'Morning edition' }] }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('NewsAPI fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-newsapi-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const configFile = join(directory, 'connections.json');
  await writeFile(configFile, JSON.stringify({
    schemaVersion: 'connectors.dex.dev/local-connections/v1alpha1',
    connections: [{
      connectorId: 'newsapi', connectionName: ConnectionName, provider: 'newsapi',
      modulePath: 'github.com/superdurable/dex-connectors-library/connectors/newsapi/go',
      configuration: { baseUrl: `http://127.0.0.1:${address.port}/v2` },
      credentials: { api_key: 'fixture-key' },
    }],
  }), { mode: 0o600 });
  const connection = newProjectConnection(await loadFromEnvironment({ DEX_CONNECTOR_CONFIG_FILE: configFile }), ConnectionName);
  const flow = new PublisherHeadlinesFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `newsapi-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { language: 'en', category: 'technology' });
    const result = await client.waitForFlow(flowId, 30_000);
    assert.equal(result.status, 'completed', result.errorMessage);
    const page = result.singleOutput<ArticlePage>();
    assert.equal(page.hasMore, true);
    assert.equal(page.page, 1);
    assert.equal(page.totalResults, 21);
    assert.deepEqual(page.articles.map(article => article.title), ['Morning edition']);
    checkStoredPage(flowId, dexAddress, page);

    const emptyId = 'newsapi-empty-' + randomUUID();
    await client.startFlow(flow, emptyId, { country: 'de' });
    const empty = await client.waitForFlow(emptyId, 30_000);
    assert.equal(empty.status, 'completed', empty.errorMessage);
    const emptyPage = { page: 1, hasMore: false, totalResults: 0, articles: [] };
    assert.deepEqual(empty.singleOutput<ArticlePage>(), emptyPage);
    checkStoredPage(emptyId, dexAddress, emptyPage);
    assert.deepEqual(paths, ['/v2/top-headlines/sources', '/v2/top-headlines/sources', '/v2/top-headlines', '/v2/top-headlines', '/v2/top-headlines/sources']);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}

function checkStoredPage(flowId: string, address: string, expected: ArticlePage): void {
  const wire = execFileSync('dexcli', ['flow', 'state', flowId, '--server', address], { encoding: 'utf8' });
  const state = JSON.parse(wire) as { attributes: { key: string; value: unknown }[] };
  assert.deepEqual(state.attributes.find(entry => entry.key === 'newsapi-publisher-headlines')?.value, expected);
}

await verifyPublisherHeadlines();
