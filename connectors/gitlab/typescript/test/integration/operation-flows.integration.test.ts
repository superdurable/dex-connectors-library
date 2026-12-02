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
import { GitLabClient } from '../../src/client.js';
import { exactIntegerJSONCodec, parseExactIntegerJSON, newConnection, CreateIssueCommentInputSchema, CreateIssueInputSchema, CreateReleaseInputSchema, EditIssueInputSchema, GetIssueInputSchema, GetReleaseInputSchema, ListReleasesInputSchema, ListRepositoryTreeInputSchema, ListUserProjectsInputSchema, UpdateReleaseInputSchema } from '../../src/index.js';
import { ConnectionName } from '../../examples/get-project/flow/workflow.js';
import { CreateIssueFlow, CreateIssueCommentFlow, GetIssueFlow, EditIssueFlow, LockIssueFlow, DeleteIssueFlow, CreateReleaseFlow, GetReleaseFlow, ListReleasesFlow, UpdateReleaseFlow, DeleteReleaseFlow, ListRepositoryTreeFlow, ListUserProjectsFlow } from '../../examples/get-project/operations.js';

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
    form?: Record<string, string[]>;
    status: number;
    headers: Record<string, string[]>;
    body: string;
  }[];
}

it('runs GitLab Flows with result read-back after an uncertain deletion', async () => {
  const address = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!address) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixtures = new URL('../../../../../conformance/connectors/gitlab/scenarios.json', import.meta.url);
  const { scenarios } = parseExactIntegerJSON(readFileSync(fixtures, 'utf8')) as { scenarios: ResourceScenario[] };
  const sampleNames = new Set([
    'createIssue-success',
    'createIssueComment-success',
    'getIssue-exact-identifiers',
    'editIssue-success',
    'lockIssue-success',
    'deleteIssue-success',
    'createRelease-created',
    'getRelease-found',
    'listReleases-listed',
    'updateRelease-clear-notes',
    'deleteRelease-malformedThenAbsent',
    'listRepositoryTree-listed',
    'listUserProjects-listed',
  ]);
  const cases = new Map(scenarios.filter(scenario => sampleNames.has(scenario.name))
    .map(scenario => [scenario.operation, scenario]));
  const pending: ResourceScenario['exchanges'] = [];
  const provider = new GitLabClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ accessToken: new SecretString('test-accesstoken') }),
  }, {
    send: async request => {
      const response = pending.shift();
      if (!response) throw new TypeError('no GitLab fixture for this request');
      const url = new URL(request.url);
      expect(request.method).toBe(response.method);
      expect(decodeURIComponent(url.pathname)).toBe(response.path);
      const query = Object.entries(response.query ?? {}).flatMap(([key, values]) => values.map(value => [key, value]));
      expect([...url.searchParams].sort()).toEqual(query.sort());
      const body = request.body ? Buffer.from(request.body).toString() : '';
      if (response.form) {
        const fields = Object.entries(response.form).flatMap(([name, values]) => values.map(value => [name, value]));
        expect([...new URLSearchParams(body)].sort()).toEqual(fields.sort());
      } else {
        expect(body ? parseExactIntegerJSON(body) : undefined).toEqual(response.requestBody);
      }
      const headers = new Map(Object.entries(request.headers ?? {}).map(([key, value]) => [key.toLowerCase(), value]));
      for (const [header, values] of Object.entries(response.requestHeaders)) {
        expect(headers.get(header.toLowerCase())).toBe(values[0]);
      }
      expect(headers.get('idempotency-key')).toBeUndefined();
      return { status: response.status, headers: response.headers, body: Buffer.from(response.body) };
    },
  });
  const connection = newConnection(provider, { provider: 'gitlab', name: ConnectionName });
  const createIssue = new CreateIssueFlow(connection);
  const createIssueComment = new CreateIssueCommentFlow(connection);
  const getIssue = new GetIssueFlow(connection);
  const editIssue = new EditIssueFlow(connection);
  const lockIssue = new LockIssueFlow(connection);
  const deleteIssue = new DeleteIssueFlow(connection);
  const createRelease = new CreateReleaseFlow(connection);
  const getRelease = new GetReleaseFlow(connection);
  const listReleases = new ListReleasesFlow(connection);
  const updateRelease = new UpdateReleaseFlow(connection);
  const deleteRelease = new DeleteReleaseFlow(connection);
  const listRepositoryTree = new ListRepositoryTreeFlow(connection);
  const listUserProjects = new ListUserProjectsFlow(connection);
  const registry = new Registry([
    createIssue,
    createIssueComment,
    getIssue,
    editIssue,
    lockIssue,
    deleteIssue,
    createRelease,
    getRelease,
    listReleases,
    updateRelease,
    deleteRelease,
    listRepositoryTree,
    listUserProjects
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-gitlab-resources-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress: address });
  const client = new Client(registry, cache, { serverAddress: address });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verifyFlow(client, createIssue, CreateIssueInputSchema.parse, cases.get('createIssue')!, pending);
    await verifyFlow(client, createIssueComment, CreateIssueCommentInputSchema.parse, cases.get('createIssueComment')!, pending);
    await verifyFlow(client, getIssue, GetIssueInputSchema.parse, cases.get('getIssue')!, pending);
    await verifyFlow(client, editIssue, EditIssueInputSchema.parse, cases.get('editIssue')!, pending);
    await verifyFlow(client, lockIssue, GetIssueInputSchema.parse, cases.get('lockIssue')!, pending);
    await verifyFlow(client, deleteIssue, GetIssueInputSchema.parse, cases.get('deleteIssue')!, pending);
    await verifyFlow(client, createRelease, CreateReleaseInputSchema.parse, cases.get('createRelease')!, pending);
    await verifyFlow(client, getRelease, GetReleaseInputSchema.parse, cases.get('getRelease')!, pending);
    await verifyFlow(client, listReleases, ListReleasesInputSchema.parse, cases.get('listReleases')!, pending);
    await verifyFlow(client, updateRelease, UpdateReleaseInputSchema.parse, cases.get('updateRelease')!, pending);
    await verifyFlow(client, deleteRelease, GetReleaseInputSchema.parse, cases.get('deleteRelease')!, pending);
    await verifyFlow(client, listRepositoryTree, ListRepositoryTreeInputSchema.parse, cases.get('listRepositoryTree')!, pending);
    await verifyFlow(client, listUserProjects, ListUserProjectsInputSchema.parse, cases.get('listUserProjects')!, pending);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }
}, 120_000);

async function verifyFlow<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: ResourceScenario,
  pending: ResourceScenario['exchanges']) {
  pending.push(...scenario.exchanges);
  const flowID = `gitlab-typescript-${scenario.operation}-${randomUUID()}`;
  await client.startFlow(flow, flowID, parse(scenario.input));
  const result = await client.waitForFlow(flowID, 30_000);
  expect(result.status, `${scenario.operation} ${result.errorMessage ?? ''}`).toBe('completed');
  expect(result.singleOutput(exactIntegerJSONCodec<unknown>())).toEqual(scenario.expected.output);
  expect(pending).toHaveLength(0);
}
