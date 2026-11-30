// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { readFile, mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import {
  Client,
  Registry,
  Worker,
  openBlobCache,
  type Flow,
} from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import {
  Client as AlphaVantageClient,
  newConnection,
  type Connection,
} from '@superdurable/connector-alphavantage';
import { AlphaVantageSearchSymbolsTypeScript } from './search-symbols.js';
import { AlphaVantageGetTimeSeriesDailyTypeScript } from './get-time-series-daily.js';
import { AlphaVantageGetCurrencyExchangeRateTypeScript } from './get-currency-exchange-rate.js';
import { AlphaVantageGetMarketStatusTypeScript } from './get-market-status.js';
import { AlphaVantageGetTopGainersLosersTypeScript } from './get-top-gainers-losers.js';

interface Recording {
  name: string;
  input: Record<string, unknown>;
  expected: { output: unknown };
  exchanges: Array<{
    path: string;
    query: Record<string, string[]>;
    status: number;
    body: string;
  }>;
}

async function verify<Input>(
  scenarios: Recording[],
  operation: string,
  makeFlow: (connection: Connection) => Flow<Input>,
): Promise<void> {
  const scenario = scenarios.find((row) => row.name === operation + '-found');
  assert(scenario);
  const exchange = scenario.exchanges[0]!;
  let calls = 0;
  const key = () => (calls === 0 ? 'test-key-123' : 'updated-test-key');
  const server = createServer((request, response) => {
    const url = new URL(request.url!, 'http://localhost');
    const expected = { ...exchange.query, apikey: [key()] };
    const query = Object.fromEntries(
      [...url.searchParams.keys()].map((name) => [
        name,
        url.searchParams.getAll(name),
      ]),
    );
    if (
      request.method !== 'GET' ||
      request.headers.accept !== 'application/json' ||
      url.pathname !== exchange.path ||
      Object.keys(query).length !== Object.keys(expected).length ||
      Object.entries(expected).some(
        ([name, value]) =>
          JSON.stringify(query[name]) !== JSON.stringify(value),
      )
    ) {
      response.writeHead(403).end('{}');
      return;
    }
    calls++;
    if (calls === 1) {
      response.writeHead(200).end('{"Note":"rate limit"}');
      return;
    }
    response
      .writeHead(exchange.status, { 'Content-Type': 'application/json' })
      .end(exchange.body);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  assert(address && typeof address !== 'string');
  const provider = new AlphaVantageClient(
    { baseUrl: `http://127.0.0.1:${address.port}` },
    { resolve: async () => ({ apiKey: new SecretString(key()) }) },
  );
  const flow = makeFlow(
    newConnection(provider, { provider: 'alphavantage', name: 'alphavantage' }),
  );
  const directory = await mkdtemp(join(tmpdir(), 'av-market-'));
  const cache = openBlobCache({ directory, maxBytes: 1 << 24 });
  const registry = new Registry([flow]);
  const serverAddress =
    process.env.DEX_FLOW_SERVICE_ADDRESS ?? '127.0.0.1:8801';
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 20000 });
    const flowId = 'av-market-' + randomUUID();
    await client.startFlow(flow, flowId, scenario.input as Input);
    const result = await client.waitForFlow(flowId, 30000);
    assert.equal(result.status, 'completed', result.errorMessage);
    assert.deepEqual(result.singleOutput(), scenario.expected.output);
    assert.equal(calls, 2);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve, reject) =>
      server.close((error) => (error ? reject(error) : resolve())),
    );
  }
}

const fixture =
  process.env.CONNECTOR_CONFORMANCE_FIXTURE ??
  new URL(
    '../../../../../conformance/connectors/alphavantage/scenarios.json',
    import.meta.url,
  );
const { scenarios } = JSON.parse(await readFile(fixture, 'utf8')) as {
  scenarios: Recording[];
};
await verify(
  scenarios,
  'searchSymbols',
  (connection) => new AlphaVantageSearchSymbolsTypeScript(connection),
);
await verify(
  scenarios,
  'getTimeSeriesDaily',
  (connection) => new AlphaVantageGetTimeSeriesDailyTypeScript(connection),
);
await verify(
  scenarios,
  'getCurrencyExchangeRate',
  (connection) => new AlphaVantageGetCurrencyExchangeRateTypeScript(connection),
);
await verify(
  scenarios,
  'getMarketStatus',
  (connection) => new AlphaVantageGetMarketStatusTypeScript(connection),
);
await verify(
  scenarios,
  'getTopGainersLosers',
  (connection) => new AlphaVantageGetTopGainersLosersTypeScript(connection),
);
