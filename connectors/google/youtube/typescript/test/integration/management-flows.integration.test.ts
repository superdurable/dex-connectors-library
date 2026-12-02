// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import * as youtube from '../../src/index.js';
import * as flows from '../../examples/management/operations.js';

interface Exchange {
  method: string;
  path: string;
  query?: Record<string, string[]>;
  requestHeaders: Record<string, string[]>;
  requestBody?: unknown;
  status: number;
  headers: Record<string, string>;
  body: string;
}
interface Scenario {
  name: string;
  input: unknown;
  expected: { output: unknown };
  exchanges: Exchange[];
}

it('runs YouTube operations through Dex and limits playlist creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../../conformance/connectors/google/youtube/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: Scenario[] };
  const byName = new Map(scenarios.map(scenario => [scenario.name, scenario]));
  const pending: Exchange[] = [];
  let marker = '';
  const reference = { provider: 'google', name: flows.ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, {
    authMethodId: 'google-oauth-manage', oauthClientId: 'app-id', oauthClientSecret: new SecretString('app-secret'),
    accessToken: new SecretString('youtube-token'), refreshToken: new SecretString('refresh-token'),
  }]]);
  const provider = new youtube.YouTubeClient({ endpoint: 'http://127.0.0.1:12345/youtube/v3' }, credentials, {
    send: async request => {
      const exchange = pending.shift();
      if (!exchange) throw new Error('unexpected YouTube request');
      const url = new URL(request.url);
      expect(request.method).toBe(exchange.method);
      expect(decodeURIComponent(url.pathname)).toBe(exchange.path);
      const query = Object.entries(exchange.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const actual = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      let expected = exchange.requestBody;
      if (request.method === 'POST' && url.pathname.endsWith('/playlists')) {
        const description = actual.snippet.description as string;
        marker = description.match(/\[dex-request:[0-9a-f]{32}\]$/)?.[0] ?? '';
        expect(marker).not.toBe('');
        expected = JSON.parse(JSON.stringify(expected).replace(/\[dex-request:[0-9a-f]{32}\]/g, marker));
      }
      expect(actual).toEqual(expected);
      const actualHeaders = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [name, expected] of Object.entries(exchange.requestHeaders))
        expect(actualHeaders.get(name.toLowerCase())).toBe(expected[0]);
      const headers = Object.fromEntries(Object.entries(exchange.headers).map(([name, value]) =>
        [name.toLowerCase(), value]));
      return { status: exchange.status, headers, body: Buffer.from(marker ? exchange.body.replace(/\[dex-request:[0-9a-f]{32}\]/g, marker) : exchange.body) };
    },
  });
  const connection = youtube.newConnection(provider, reference);
  const listChannels = new flows.ListChannelsFlow(connection);
  const updateChannel = new flows.UpdateChannelFlow(connection);
  const listVideos = new flows.ListVideosFlow(connection);
  const listVideoCategories = new flows.ListVideoCategoriesFlow(connection);
  const rateVideo = new flows.RateVideoFlow(connection);
  const deleteVideo = new flows.DeleteVideoFlow(connection);
  const updateVideo = new flows.UpdateVideoFlow(connection);
  const createPlaylist = new flows.CreatePlaylistFlow(connection);
  const getPlaylistItem = new flows.GetPlaylistItemFlow(connection);
  const deletePlaylistItem = new flows.DeletePlaylistItemFlow(connection);
  const getPlaylist = new flows.GetPlaylistFlow(connection);
  const listPlaylists = new flows.ListPlaylistsFlow(connection);
  const updatePlaylist = new flows.UpdatePlaylistFlow(connection);
  const deletePlaylist = new flows.DeletePlaylistFlow(connection);
  const registry = new Registry([
    listChannels,
    updateChannel,
    listVideos,
    listVideoCategories,
    rateVideo,
    deleteVideo,
    updateVideo,
    createPlaylist,
    getPlaylistItem,
    deletePlaylistItem,
    getPlaylist,
    listPlaylists,
    updatePlaylist,
    deletePlaylist,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-youtube-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, listChannels, youtube.ListChannelsInputSchema.parse, byName.get('listChannels-listed')!, pending);
    await verify(client, updateChannel, youtube.UpdateChannelInputSchema.parse, byName.get('updateChannel-updated')!, pending);
    await verify(client, listVideos, youtube.ListVideosInputSchema.parse, byName.get('listVideos-listed')!, pending);
    await verify(client, listVideoCategories, youtube.ListVideoCategoriesInputSchema.parse, byName.get('listVideoCategories-listed')!, pending);
    await verify(client, rateVideo, youtube.RateVideoInputSchema.parse, byName.get('rateVideo-rated')!, pending);
    await verify(client, deleteVideo, youtube.GetVideoInputSchema.parse, byName.get('deleteVideo-deleted')!, pending);
    await verify(client, updateVideo, youtube.UpdateVideoInputSchema.parse, byName.get('updateVideo-updated')!, pending);
    await verify(client, createPlaylist, youtube.CreatePlaylistInputSchema.parse, byName.get('createPlaylist-created')!, pending);
    await verify(client, getPlaylistItem, youtube.PlaylistItemIDInputSchema.parse, byName.get('getPlaylistItem-found')!, pending);
    await verify(client, deletePlaylistItem, youtube.PlaylistItemIDInputSchema.parse, byName.get('deletePlaylistItem-deleted')!, pending);
    await verify(client, getPlaylist, youtube.GetPlaylistInputSchema.parse, byName.get('getPlaylist-found')!, pending);
    await verify(client, listPlaylists, youtube.ListPlaylistsInputSchema.parse, byName.get('listPlaylists-listed')!, pending);
    await verify(client, updatePlaylist, youtube.UpdatePlaylistInputSchema.parse, byName.get('updatePlaylist-updated')!, pending);
    await verify(client, deletePlaylist, youtube.GetPlaylistInputSchema.parse, byName.get('deletePlaylist-deleted')!, pending);
    await verify(client, createPlaylist, youtube.CreatePlaylistInputSchema.parse, byName.get('createPlaylist-readbackConfirmed')!, pending);

    const list = byName.get('listVideos-listed')!;
    const largeCount = '9223372036854775807';
    await verify(client, listVideos, youtube.ListVideosInputSchema.parse, {
      ...list, name: 'listVideos-exact-int64',
      expected: { output: youtube.parseExactIntegerJSON(JSON.stringify(list.expected.output)
        .replace('"viewCount":1200', `"viewCount":${largeCount}`)) },
      exchanges: list.exchanges.map(exchange => ({
        ...exchange, body: exchange.body.replace('"viewCount":"1200"', `"viewCount":"${largeCount}"`),
      })),
    }, pending);

    const uncertain = byName.get('createPlaylist-uncertain')!;
    pending.push(...uncertain.exchanges);
    const id = `youtube-create-send-cap-${randomUUID()}`;
    await client.startFlow(createPlaylist, id, youtube.CreatePlaylistInputSchema.parse(uncertain.input));
    const outcome = await client.waitForFlow(id, 30_000);
    expect(outcome.status).toBe('failed');
    expect(outcome.errorMessage).toMatch(/uncertain/i);
    expect(pending).toHaveLength(0);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
  scenario: Scenario, pending: Exchange[]): Promise<void> {
  pending.push(...scenario.exchanges);
  const id = `youtube-typescript-${scenario.name}-${randomUUID()}`;
  await client.startFlow(flow, id, parse(scenario.input));
  const result = await client.waitForFlow(id, 30_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput(youtube.exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
