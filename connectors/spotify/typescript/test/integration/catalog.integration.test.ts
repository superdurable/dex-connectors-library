// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import type { ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { expect, it } from 'vitest';
import {
  SpotifyClient,
  newConnection,
  exactIntegerJSONCodec,
  parseExactIntegerJSON,
} from '@superdurable/connector-spotify';
import {
  ConnectionName,
  SpotifyCatalogFlow,
  catalogResult,
  type CatalogRequest,
} from '../../examples/catalog/flow/workflow.js';

interface Scenario {
  name: string;
  operation: string;
  input: Omit<CatalogRequest, 'operation'> & {
    albumId?: string;
    artistId?: string;
    trackId?: string;
    playlistId?: string;
  };
  exchanges: { path: string; query?: Record<string, string[]>; body: string }[];
  expected: { branch: string; output: unknown };
}

class CatalogProvider {
  requests = 0;
  readonly counts = new Map<string, number>();
  constructor(private readonly rows: Scenario[]) {}
  async send(request: ProviderRequest) {
    const url = new URL(request.url);
    const row = this.rows.find((row) => {
      const exchange = row.exchanges[0]!;
      return (
        url.pathname === exchange.path &&
        (url.searchParams.get('type') ?? '') === (exchange.query?.type?.[0] ?? '')
      );
    });
    if (!row) throw new Error('unexpected Spotify catalog request');
    expect(request.method).toBe('GET');
    expect(request.headers?.Authorization).toBe('Bearer one-use-token');
    const exchange = row.exchanges[0]!;
    expect(Object.fromEntries(url.searchParams)).toEqual(
      Object.fromEntries(Object.entries(exchange.query ?? {}).map(([k, v]) => [k, v[0]])),
    );
    this.requests++;
    const count = (this.counts.get(row.operation) ?? 0) + 1;
    this.counts.set(row.operation, count);
    if (row.operation === 'searchArtists' && count === 1)
      return { status: 503, headers: {}, body: Buffer.alloc(0) };
    return { status: 200, headers: {}, body: Buffer.from(exchange.body) };
  }
}

it('runs every catalog query through Dex and persists the exact Go result after retries', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('DEX_FLOW_SERVICE_ADDRESS is required');
  const file =
    process.env.CONNECTOR_CONFORMANCE_FIXTURE ||
    new URL('../../../../../conformance/connectors/spotify/scenarios.json', import.meta.url);
  const fixtures = parseExactIntegerJSON(await readFile(file, 'utf8')) as { scenarios: Scenario[] };
  const selected = new Map<string, Scenario>();
  for (const row of fixtures.scenarios) {
    if (row.operation === 'listPlaylistTracks' || !['found', 'listed'].includes(row.expected.branch))
      continue;
    if (!selected.has(row.operation) || row.name === 'searchArtistsLargeTotal')
      selected.set(row.operation, row);
  }
  expect(selected.size).toBe(11);
  const provider = new CatalogProvider([...selected.values()]);
  const reference = { provider: 'spotify', name: ConnectionName };
  const spotify = new SpotifyClient(
    {},
    new StaticCredentialProvider([[reference, { accessToken: new SecretString('one-use-token') }]]),
    { send: provider.send.bind(provider) },
  );
  const flow = new SpotifyCatalogFlow(newConnection(spotify, reference));
  const directory = await mkdtemp(join(tmpdir(), 'dex-spotify-catalog-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    for (const row of selected.values()) {
      const { albumId, artistId, trackId, playlistId, ...fields } = row.input;
      const resourceId = albumId ?? artistId ?? trackId ?? playlistId;
      const flowId = 'spotify-catalog-' + randomUUID();
      await client.startFlow(flow, flowId, {
        operation: row.operation,
        ...fields,
        ...(resourceId ? { resourceId } : {}),
      });
      const result = await client.waitForFlow(flowId, 45_000);
      expect(result.status, result.errorMessage).toBe('completed');
      expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(row.expected.output);
      const [persisted] = await client.getAttributes(flowId, catalogResult);
      expect(persisted).toEqual(row.expected.output);
      expect(provider.counts.get(row.operation)).toBe(row.operation === 'searchArtists' ? 2 : 1);
    }
    expect(provider.requests).toBe(12);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);
