// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { readFileSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { VercelClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CancelDeploymentInputSchema, CreateProjectInputSchema, DeleteDeploymentInputSchema, DeleteProjectInputSchema, GetProjectInputSchema, ListProjectDomainsInputSchema, ListProjectsInputSchema, ProjectDomainInputSchema, UpdateProjectDomainInputSchema, UpdateProjectInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/vercel-lookup/flow/workflow.js';
import { CancelDeploymentFlow, DeleteDeploymentFlow, ListProjectsFlow, GetProjectFlow, CreateProjectFlow, UpdateProjectFlow, DeleteProjectFlow, ListProjectDomainsFlow, GetProjectDomainFlow, AddProjectDomainFlow, UpdateProjectDomainFlow, RemoveProjectDomainFlow, VerifyProjectDomainFlow } from '../../examples/vercel-lookup/operations.js';

interface ResourceScenario {
  name: string;
  operation: string;
  input: unknown;
  expected: { output: unknown };
  exchanges: {
    method: string;
    path: string;
    query?: Record<string, string[]>;
    requestHeaders: Record<string, string[]>;
    requestBody?: unknown;
    status: number;
    headers: Record<string, string[]>;
    body: string;
  }[];
}

it('runs Vercel resource Flows through a Dex Worker and retries creation', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/vercel/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'cancelDeployment-exact-timestamp',
    'deleteDeployment-deleted',
    'listProjects-exact-cursor',
    'getProject-found',
    'createProject-created',
    'updateProject-updated',
    'deleteProject-deleted',
    'listProjectDomains-exact-cursor',
    'getProjectDomain-success',
    'addProjectDomain-success',
    'updateProjectDomain-success',
    'removeProjectDomain-success',
    'verifyProjectDomain-success',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const replies = new Map([...cases.values()].map(scenario => {
    const exchange = scenario.exchanges[0]!;
    return [`${exchange.method} ${exchange.path}`, exchange];
  }));
  const retryTargets = new Set(['POST /v9/projects', 'POST /v10/projects/prj_meridian1/domains']);
  const received: string[] = [];
  const provider = new VercelClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ accessToken: new SecretString('test-accesstoken') }),
  }, {
    send: async request => {
      const url = new URL(request.url);
      const target = `${request.method} ${decodeURIComponent(url.pathname)}`;
      const response = replies.get(target);
      if (!response) throw new Error('no Vercel fixture for ' + url.pathname);
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body: unknown = request.body ? JSON.parse(Buffer.from(request.body).toString()) : undefined;
      expect(body).toEqual(response.requestBody);
      expect(headers.get('idempotency-key')).toBeUndefined();
      received.push(target);
      if (retryTargets.has(target) && received.filter(item => item === target).length === 1) {
        return { status: 503, headers: {}, body: new Uint8Array() };
      }
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'vercel', name: ConnectionName });
  const cancelDeployment = new CancelDeploymentFlow(connection);
  const deleteDeployment = new DeleteDeploymentFlow(connection);
  const listProjects = new ListProjectsFlow(connection);
  const getProject = new GetProjectFlow(connection);
  const createProject = new CreateProjectFlow(connection);
  const updateProject = new UpdateProjectFlow(connection);
  const deleteProject = new DeleteProjectFlow(connection);
  const listProjectDomains = new ListProjectDomainsFlow(connection);
  const getProjectDomain = new GetProjectDomainFlow(connection);
  const addProjectDomain = new AddProjectDomainFlow(connection);
  const updateProjectDomain = new UpdateProjectDomainFlow(connection);
  const removeProjectDomain = new RemoveProjectDomainFlow(connection);
  const verifyProjectDomain = new VerifyProjectDomainFlow(connection);
  const registry = new Registry([cancelDeployment, deleteDeployment, listProjects, getProject, createProject, updateProject, deleteProject, listProjectDomains, getProjectDomain, addProjectDomain, updateProjectDomain, removeProjectDomain, verifyProjectDomain]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-vercel-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, cancelDeployment, CancelDeploymentInputSchema.parse, cases.get('cancelDeployment')!);
    await verifyFlow(client, deleteDeployment, DeleteDeploymentInputSchema.parse, cases.get('deleteDeployment')!);
    await verifyFlow(client, listProjects, ListProjectsInputSchema.parse, cases.get('listProjects')!);
    await verifyFlow(client, getProject, GetProjectInputSchema.parse, cases.get('getProject')!);
    await verifyFlow(client, createProject, CreateProjectInputSchema.parse, cases.get('createProject')!);
    await verifyFlow(client, updateProject, UpdateProjectInputSchema.parse, cases.get('updateProject')!);
    await verifyFlow(client, deleteProject, DeleteProjectInputSchema.parse, cases.get('deleteProject')!);
    await verifyFlow(client, listProjectDomains, ListProjectDomainsInputSchema.parse, cases.get('listProjectDomains')!);
    await verifyFlow(client, getProjectDomain, ProjectDomainInputSchema.parse, cases.get('getProjectDomain')!);
    await verifyFlow(client, addProjectDomain, ProjectDomainInputSchema.parse, cases.get('addProjectDomain')!);
    await verifyFlow(client, updateProjectDomain, UpdateProjectDomainInputSchema.parse, cases.get('updateProjectDomain')!);
    await verifyFlow(client, removeProjectDomain, ProjectDomainInputSchema.parse, cases.get('removeProjectDomain')!);
    await verifyFlow(client, verifyProjectDomain, ProjectDomainInputSchema.parse, cases.get('verifyProjectDomain')!);
    expect(received.sort()).toEqual([...replies.keys(), ...retryTargets].sort());
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario) {
  const flowID = `vercel-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
}
