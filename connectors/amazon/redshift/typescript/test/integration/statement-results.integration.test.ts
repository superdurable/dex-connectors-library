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
import { AmazonRedshiftClient } from '../../src/client.js';
import { newConnection, type StatementCancellation, type StatementIdentity, type StatementPage, type StatementResultPage, type StatementStatus, type Credentials } from '../../src/index.js';
import { ConnectionName, StatementResultsFlow } from '../../examples/statement-results/flow.js';
import { CancelStatementFlow, DescribeStatementFlow, ExecuteStatementFlow, ListStatementsFlow } from '../../examples/statement-results/management.js';

it('runs signed statement operations and retries through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const targets: string[] = [];
  const submittedBodies: Record<string, unknown>[] = [];
  const listingBodies: Record<string, unknown>[] = [];
  const statementId = 'd9b6c0c9-0747-4bf4-b142-e8883122f766';
  const server = createServer(async (request, response) => {
    if (!request.headers.authorization?.includes('/eu-west-1/redshift-data/aws4_request')) { response.writeHead(401).end(); return; }
    const target = request.headers['x-amz-target'];
    if (request.method !== 'POST' || request.url !== '/' || typeof target !== 'string') { response.writeHead(404).end(); return; }
    const action = target.replace('RedshiftData.', '');
    targets.push(action);
    const chunks: Buffer[] = [];
    for await (const chunk of request) chunks.push(Buffer.from(chunk));
    const body = JSON.parse(Buffer.concat(chunks).toString()) as Record<string, unknown>;
    const reply = (status: number, result: unknown) =>
      response.writeHead(status, { 'Content-Type': 'application/json' }).end(JSON.stringify(result));
    if (action === 'ExecuteStatement') submittedBodies.push(body);
    if ((action === 'GetStatementResult' || action === 'ExecuteStatement') && targets.indexOf(action) === targets.length - 1) {
      reply(503, {}); return;
    }
    if (action === 'GetStatementResult') { reply(200, { Records: [[{ stringValue: 'example' }]], TotalNumRows: 1 }); return; }
    if (action === 'ExecuteStatement') { reply(200, { Id: statementId }); return; }
    if (action === 'ListStatements') {
      listingBodies.push(body);
      reply(200, { Statements: [{ Id: statementId, Status: 'STARTED' }], NextToken: 'next' }); return;
    }
    if (body.Id !== statementId) { reply(400, { message: 'unexpected ID' }); return; }
    if (action === 'CancelStatement') { reply(200, { Status: false }); return; }
    if (action === 'DescribeStatement') {
      reply(200, { Id: statementId, Status: targets.includes('CancelStatement') ? 'ABORTED' : 'STARTED', HasResultSet: false });
      return;
    }
    reply(400, { message: 'unexpected test action' });
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Amazon Redshift fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-redshift-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { accessKeyId: new SecretString('AKIAREDSHIFTCONNECTOR'), secretAccessKey: new SecretString('redshift-test-secret'), sessionToken: new SecretString('') };
  const provider = new AmazonRedshiftClient({ endpoint: `http://127.0.0.1:${address.port}`, region: 'eu-west-1' }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'amazon-redshift', name: ConnectionName });
  const flow = new StatementResultsFlow(connection);
  const execute = new ExecuteStatementFlow(connection);
  const describe = new DescribeStatementFlow(connection);
  const list = new ListStatementsFlow(connection);
  const cancel = new CancelStatementFlow(connection);
  const registry = new Registry([flow, execute, describe, list, cancel]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `redshift-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { statementId, nextToken: '' });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<StatementResultPage>().records).toEqual([[{ stringValue: 'example' }]]);
    const executeId = `redshift-execute-typescript-${randomUUID()}`;
    await client.startFlow(execute, executeId, { workgroupName: 'example-workgroup', database: 'dev', sql: 'SELECT 1' });
    const submitted = await client.waitForFlow(executeId, 25_000);
    expect(submitted.status, submitted.errorMessage).toBe('completed');
    expect(submitted.singleOutput<StatementIdentity>().id).toBe(statementId);
    expect(submittedBodies).toHaveLength(2);
    expect(submittedBodies[0]).toEqual(submittedBodies[1]);
    expect(submittedBodies[0]).toEqual({ ClientToken: expect.any(String), WorkgroupName: 'example-workgroup', Database: 'dev', Sql: 'SELECT 1', ResultFormat: 'JSON' });

    const describeId = `redshift-describe-typescript-${randomUUID()}`;
    await client.startFlow(describe, describeId, { statementId });
    const described = await client.waitForFlow(describeId, 25_000);
    expect(described.status, described.errorMessage).toBe('completed');
    expect(described.singleOutput<StatementStatus>().status).toBe('STARTED');

    const listId = `redshift-list-typescript-${randomUUID()}`;
    await client.startFlow(list, listId, { maxResults: 2, nextToken: 'current' });
    const listed = await client.waitForFlow(listId, 25_000);
    expect(listed.status, listed.errorMessage).toBe('completed');
    expect(listed.singleOutput<StatementPage>().nextToken).toBe('next');
    expect(listingBodies).toEqual([{ MaxResults: 2, NextToken: 'current' }]);

    const cancelId = `redshift-cancel-typescript-${randomUUID()}`;
    await client.startFlow(cancel, cancelId, { statementId });
    const canceled = await client.waitForFlow(cancelId, 25_000);
    expect(canceled.status, canceled.errorMessage).toBe('completed');
    expect(canceled.singleOutput<StatementCancellation>().canceled).toBe(true);
    expect(targets).toEqual(['GetStatementResult', 'GetStatementResult', 'ExecuteStatement', 'ExecuteStatement', 'DescribeStatement', 'ListStatements', 'CancelStatement', 'DescribeStatement']);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);
