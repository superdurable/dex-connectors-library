// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { DatabricksClient } from '../../src/client.js';
import { newConnection, CreateJobInputSchema, UpdateJobNameInputSchema, DeleteJobInputSchema, ListJobsInputSchema, GetJobInputSchema, ListJobRunsInputSchema, RunJobInputSchema, CancelJobRunInputSchema, type JobRunStatus, type Credentials } from '../../src/index.js';
import { ConnectionName, JobRunInspectionFlow } from '../../examples/job-run-inspection/flow.js';
import { CreateJobFlow, UpdateJobNameFlow, DeleteJobFlow, ListJobsFlow, GetJobFlow, ListJobRunsFlow, RunJobFlow, CancelJobRunFlow } from '../../examples/job-run-inspection/operations.js';

it('retries a provider 503 and persists the job_run through real Dex', async () => {
  const dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const runId = '455644833';
  let attempts = 0;
  const server = createServer((request, response) => {
    if (request.headers.authorization !== 'Bearer sample-databricks-api-token') { response.writeHead(401).end(); return; }
    if (request.url !== `/api/2.2/jobs/runs/get?run_id=${encodeURIComponent(runId)}`) { response.writeHead(404).end(); return; }
    attempts++;
    if (attempts === 1) { response.writeHead(503).end(); return; }
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({
      run_id: 455644833, status: { state: 'RUNNING' },
    }));
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('Databricks fixture port unavailable');
  const directory = await mkdtemp(join(tmpdir(), 'dex-databricks-ts-integration-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const credentials: Credentials = { apiToken: new SecretString('sample-databricks-api-token') };
  const provider = new DatabricksClient({ baseUrl: `http://127.0.0.1:${address.port}` }, {
    resolve: async () => credentials,
  });
  const connection = newConnection(provider, { provider: 'databricks', name: ConnectionName });
  const flow = new JobRunInspectionFlow(connection);
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `databricks-typescript-${randomUUID()}`;
    await client.startFlow(flow, flowId, { runId });
    const result = await client.waitForFlow(flowId, 60_000);
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput<JobRunStatus>().id).toBe(runId);
    expect(result.singleOutput<JobRunStatus>().status).toBe('RUNNING');
    expect(attempts).toBe(2);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await rm(directory, { recursive: true, force: true });
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}, 120_000);

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  exchanges: {
    path: string;
    query?: Record<string, string[]>;
    body: string;
    method: string;
    status: number;
    requestBody?: unknown;
    requestHeaders: Record<string, string[]>;
  }[];
  expected: { output: unknown };
}

it('runs all Databricks operation Flows through real Dex with Go-recorded replies', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev service');
  const fixture = new URL('../../../../../conformance/connectors/databricks/scenarios.json', import.meta.url);
  const { scenarios } = JSON.parse(readFileSync(fixture, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames: Record<string, string> = {"createJob": "createJob-success", "updateJobName": "updateJobName-success", "deleteJob": "deleteJob-success", "listJobs": "listJobs-listed", "getJob": "getJob-found", "listJobRuns": "listJobRuns-listed", "runJob": "runJob-started", "cancelJobRun": "cancelJobRun-cancelled"};
  const cases = new Map(scenarios.filter(scenario =>
    scenario.name === sampleNames[scenario.operation],
  ).map(scenario => [
    'Databricks' + scenario.operation[0]?.toUpperCase() + scenario.operation.slice(1) + 'TypeScript',
    scenario,
  ]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const received: string[] = [];
  const runTokens: string[] = [];
  const retriedRequests = ['POST /api/2.2/jobs/create', 'POST /api/2.2/jobs/run-now'];
  const provider = new DatabricksClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ apiToken: new SecretString('sample-databricks-api-token') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${url.pathname}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Go fixture for ' + url.pathname);
      for (const [header, values] of Object.entries(response.requestHeaders)) expect(request.headers?.[header]).toBe(values[0]);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? JSON.parse(Buffer.from(request.body).toString()) as { idempotency_token?: string } : undefined;
      if (target.endsWith('/run-now')) {
        if (!body?.idempotency_token) throw new Error('run token missing');
        expect(body.idempotency_token).toMatch(/^[0-9a-f-]{36}$/u);
        runTokens.push(body.idempotency_token);
        body.idempotency_token = (response.requestBody as { idempotency_token: string }).idempotency_token;
      }
      expect(body).toEqual(response.requestBody);
      received.push(target);
      if (retriedRequests.includes(target) && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: {}, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'databricks', name: ConnectionName });
  const createJob = new CreateJobFlow(connection);
  const updateJobName = new UpdateJobNameFlow(connection);
  const deleteJob = new DeleteJobFlow(connection);
  const listJobs = new ListJobsFlow(connection);
  const getJob = new GetJobFlow(connection);
  const listJobRuns = new ListJobRunsFlow(connection);
  const runJob = new RunJobFlow(connection);
  const cancelJobRun = new CancelJobRunFlow(connection);
  const registry = new Registry([
    createJob,
    updateJobName,
    deleteJob,
    listJobs,
    getJob,
    listJobRuns,
    runJob,
    cancelJobRun,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-databricks-ts-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyResourceFlow(client, createJob, CreateJobInputSchema.parse, cases);
    await verifyResourceFlow(client, updateJobName, UpdateJobNameInputSchema.parse, cases);
    await verifyResourceFlow(client, deleteJob, DeleteJobInputSchema.parse, cases);
    await verifyResourceFlow(client, listJobs, ListJobsInputSchema.parse, cases);
    await verifyResourceFlow(client, getJob, GetJobInputSchema.parse, cases);
    await verifyResourceFlow(client, listJobRuns, ListJobRunsInputSchema.parse, cases);
    await verifyResourceFlow(client, runJob, RunJobInputSchema.parse, cases);
    await verifyResourceFlow(client, cancelJobRun, CancelJobRunInputSchema.parse, cases);
    expect(received.sort()).toEqual([...replies.keys(), ...retriedRequests].sort());
    expect(runTokens).toHaveLength(2);
    expect(runTokens[0]).toBe(runTokens[1]);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyResourceFlow<Input>(
  client: Client, flow: Flow<Input>, parse: (input: unknown) => Input, cases: Map<string, ResourceScenario>,
): Promise<void> {
  const scenario = cases.get(flow.getFlowType());
  if (!scenario) throw new Error('no Go fixture for ' + flow.getFlowType());
  const flowId = 'databricks-typescript-' + randomUUID();
  await client.startFlow(flow, flowId, parse(scenario.input));
  const result = await client.waitForFlow(flowId, 60_000);
  expect(result.status, result.errorMessage).toBe('completed');
  expect(result.singleOutput<unknown>()).toEqual(scenario.expected.output);
}
