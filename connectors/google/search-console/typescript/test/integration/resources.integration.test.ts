// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Attribute, Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import {
  answerRecordedRequest,
  loadScenarios,
  ExchangeRecorder,
} from '../../../../../../conformance/runners/typescript/connector_scenarios.js';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import {
  SearchConsoleClient,
  exactIntegerJSONCodec, parseExactIntegerJSON,
  newConnection,
  type Connection,
  GetSitemapInputSchema,
  ListSitemapsInputSchema,
  GetSiteInputSchema,
  QuerySearchAnalyticsInputSchema,
  InspectURLInputSchema,
} from '../../src/index.js';
import { GetSitemapFlow } from '../../examples/sites/getSitemap.js';
import { ListSitemapsFlow } from '../../examples/sites/listSitemaps.js';
import { GetSiteFlow } from '../../examples/sites/getSite.js';
import { QuerySearchAnalyticsFlow } from '../../examples/sites/querySearchAnalytics.js';
import { InspectURLFlow } from '../../examples/sites/inspectURL.js';
const scenarios = loadScenarios(
  new URL('../../../../../../conformance/connectors/google/search-console/scenarios.json', import.meta.url),
);
function bindExample<I>(
  FlowType: new (connection: Connection) => Flow<I>,
  schema: { parse(value: unknown): I },
) {
  return (connection: Connection) => {
    const flow = new FlowType(connection);
    return {
      flow,
      start: (client: Client, id: string, value: unknown) => client.startFlow(flow, id, schema.parse(value)),
    };
  };
}

const flows = {
  getSitemap: bindExample(GetSitemapFlow, GetSitemapInputSchema),
  listSitemaps: bindExample(ListSitemapsFlow, ListSitemapsInputSchema),
  getSite: bindExample(GetSiteFlow, GetSiteInputSchema),
  querySearchAnalytics: bindExample(QuerySearchAnalyticsFlow, QuerySearchAnalyticsInputSchema),
  inspectURL: bindExample(InspectURLFlow, InspectURLInputSchema),
};
it.each(Object.entries(flows))(
  'runs %s through a real Dex Worker',
  async (operation, bind) => {
    const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
    if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running Dex service');
    const scenario = scenarios.find((row) => row.name === operation + '-success');
    if (!scenario) throw new Error('missing successful Go recording');
    const sitemap = operation === 'getSitemap' || operation === 'listSitemaps';
    const providerScenario = structuredClone(scenario);
    if (sitemap) {
      const exchange = providerScenario.exchanges[0]!;
      exchange.body = exchange.body!.replace('"errors":"2"', '"errors":9223372036854775807')
        .replace('"warnings":"1"', '"warnings":"9007199254740993"');
    }
    const recorder = new ExchangeRecorder(providerScenario, '');
    const provider = new SearchConsoleClient(
      { baseUrl: 'https://sites.example', inspectionBaseUrl: 'https://inspect.example' },
      {
        resolve: async () => ({
          oauthClientId: 'synthetic-client',
          oauthClientSecret: new SecretString('synthetic-secret'),
          accessToken: new SecretString('test-search-console-token'),
          refreshToken: new SecretString('synthetic-refresh'),
        }),
      },
      {
        send: (request) => {
          expect(new URL(request.url).hostname).toBe(operation === 'inspectURL' ? 'inspect.example' : 'sites.example');
          return answerRecordedRequest(recorder, request, (before) => new ProviderTransportError(before));
        },
      },
    );
    const { flow, start } = bind(
      newConnection(provider, { provider: 'google-search-console', name: 'google-search-console' }),
    );
    const registry = new Registry([flow]);
    const directory = await mkdtemp(join(tmpdir(), 'search-console-ts-'));
    const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
    const worker = new Worker(registry, cache, { serverAddress: address });
    const client = new Client(registry, cache, { serverAddress: address });
    try {
      await worker.start();
      await worker.waitPullRegistered({ timeoutMs: 30000 });
      const id = 'search-console-' + randomUUID();
      await start(client, id, scenario.input);
      const result = await client.waitForFlow(id, 30000);
      expect(result.status, result.errorMessage).toBe('completed');
      const expected = JSON.stringify(scenario.expected.output);
      const output = result.singleOutput(exactIntegerJSONCodec());
      expect(output).toEqual(parseExactIntegerJSON(sitemap
        ? expected.replace('"errors":2', '"errors":9223372036854775807').replace('"warnings":1', '"warnings":9007199254740993')
        : expected));
      if (sitemap) {
        const attribute = flow.getPersistenceSchema?.().attributes?.[0];
        if (!(attribute instanceof Attribute)) throw new Error('missing registered sitemap Attribute');
        const [stored] = await client.getAttributes(id, attribute);
        expect(stored).toEqual(output);
        expect(JSON.stringify(stored)).toContain('"errors":9223372036854775807');
      }
      recorder.finish();
    } finally {
      await client.close();
      await worker.close();
      cache.close();
      await rm(directory, { recursive: true, force: true });
    }
  },
  60000,
);
