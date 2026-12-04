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
import { AmazonLambdaClient } from '../../src/client.js';
import {
  newConnection,
  type FunctionPage,
  type FunctionWriteResult,
  type FunctionDetails,
  type Credentials,
} from '../../src/index.js';
import { ConnectionName, FunctionLookupFlow } from '../../examples/function-lookup/flow.js';

import { ListFunctionsFlow } from '../../examples/function-lookup/list-functions.js';
import { DeleteFunctionFlow } from '../../examples/function-lookup/delete-function.js';
import { UpdateFunctionDescriptionFlow } from '../../examples/function-lookup/update-function-description.js';

it('retries a provider 503 and persists the function metadata through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const functionName = 'example-function';
  let attempts = 0;
  const methods: string[] = [];
  const server = createServer(async (request, response) => {
    methods.push(request.method ?? '');
    const identity = { FunctionName: 'example-function', FunctionArn: 'arn:example' };
    if (request.method === 'PUT') {
      let body = '';
      for await (const chunk of request) body += chunk;
      if (
        request.url !== '/2015-03-31/functions/example-function/configuration' ||
        JSON.parse(body).Description !== 'Updated via Dex'
      ) {
        response.writeHead(400).end();
        return;
      }
      if (methods.filter((m) => m === 'PUT').length === 1) {
        response.writeHead(409, { 'Retry-After': '1' }).end();
        return;
      }
      response.writeHead(200).end(JSON.stringify(identity));
      return;
    }
    if (request.method === 'DELETE' && request.url === '/2015-03-31/functions/example-function') {
      response.writeHead(204).end();
      return;
    }
    if (
      request.method === 'GET' &&
      request.url?.startsWith('/2015-03-31/functions?') &&
      new URL(request.url, 'http://localhost').searchParams.get('Marker') === 'cursor +'
    ) {
      response.writeHead(200).end(JSON.stringify({ Functions: [identity], NextMarker: 'next' }));
      return;
    }

    if (!request.headers.authorization?.includes('/eu-west-1/lambda/aws4_request')) {
      response.writeHead(401).end();
      return;
    }
    if (request.method !== 'GET' || request.url !== '/2015-03-31/functions/example-function') {
      response.writeHead(404).end();
      return;
    }
    attempts++;
    if (attempts === 1) {
      response.writeHead(503).end();
      return;
    }
    response
      .writeHead(200, { 'Content-Type': 'application/json' })
      .end(
        JSON.stringify({
          Configuration: {
            FunctionName: 'example-function',
            FunctionArn: 'arn:aws:lambda:eu-west-1:123456789012:function:example-function',
          },
        }),
      );
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Amazon Lambda fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-lambda-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = {
    accessKeyId: new SecretString('AKIALAMBDACONNECTOR'),
    secretAccessKey: new SecretString('lambda-test-secret'),
    sessionToken: new SecretString(''),
  };
  const provider = new AmazonLambdaClient(
    { endpoint: `http://127.0.0.1:${address.port}`, region: 'eu-west-1' },
    {
      resolve: async () => credentials,
    },
  );
  const connection = newConnection(provider, { provider: 'amazon-lambda', name: ConnectionName });
  const flow = new FunctionLookupFlow(connection);
  const listing = new ListFunctionsFlow(connection),
    updating = new UpdateFunctionDescriptionFlow(connection),
    deleting = new DeleteFunctionFlow(connection);
  const registry = new Registry([flow, listing, updating, deleting]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `lambda-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { functionName });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<FunctionDetails>().name).toBe('example-function');
    expect(attempts).toBe(2);
    const listId = randomUUID();
    await client.startFlow(listing, listId, { marker: 'cursor +', maxItems: 2 });
    const page = (await client.waitForFlow(listId, 30_000)).singleOutput<FunctionPage>();
    expect(page.nextMarker).toBe('next');
    expect(page.functions?.[0]?.name).toBe(functionName);
    const updateId = randomUUID();
    await client.startFlow(updating, updateId, { functionName, description: 'Updated via Dex' });
    expect((await client.waitForFlow(updateId, 30_000)).singleOutput<FunctionDetails>().arn).toBe(
      'arn:example',
    );
    const deleteId = randomUUID();
    await client.startFlow(deleting, deleteId, { functionName });
    expect((await client.waitForFlow(deleteId, 30_000)).singleOutput<FunctionWriteResult>().applied).toBe(
      true,
    );
    expect(methods).toEqual(['GET', 'GET', 'GET', 'PUT', 'PUT', 'DELETE']);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>((resolve) => server.close(() => resolve()));
  }
}, 120_000);
