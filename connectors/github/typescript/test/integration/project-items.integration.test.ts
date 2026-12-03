// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { once } from 'node:events';
import { mkdtemp, rm } from 'node:fs/promises';
import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { afterAll, beforeAll, expect, it } from 'vitest';
import { GitHubClient, ProjectsAuthMethodID, RepositoryAuthMethodID } from '../../src/client.js';
import { newConnection } from '../../src/index.js';
import { ConnectionName, ProjectItemsFlow, type ProjectItemsInput, type ProjectItemsReport } from '../../examples/project-items/flow/workflow.js';

const token = 'github-integration-token';
const projectId = 'PVT_fakeProject';
const issueUrl = 'https://github.com/octocat/hello-world/issues/42';
const fields = [
  { id: 'PVTF_title', name: 'Title', dataType: 'TITLE' },
  { id: 'PVTSSF_status', name: 'Status', dataType: 'SINGLE_SELECT', options: [{ id: 'f75ad846', name: 'Todo' }, { id: '47fc9ee4', name: 'In progress' }, { id: '98236657', name: 'Done' }] },
  { id: 'PVTF_estimate', name: 'Estimate', dataType: 'NUMBER' },
  { id: 'PVTF_target', name: 'Target date', dataType: 'DATE' },
  { id: 'PVTF_notes', name: 'Notes', dataType: 'TEXT' },
];

interface FakeItem { id: string; contentId: string; values: Map<string, Record<string, unknown>> }

/** Local stand-in for GitHub's GraphQL endpoint with one project and fixed fields. */
class ProjectProvider {
  readonly items: FakeItem[] = [];
  readonly sentFieldValues: string[] = [];
  requestCount = 0;
  clears = 0;
  /** Field updates applied and then answered with 502. */
  failFieldUpdates = 0;

  addItem(contentId: string): FakeItem {
    const existing = this.items.find(item => item.contentId === contentId);
    if (existing) return existing;
    const item = { id: `PVTI_item${this.items.length + 1}`, contentId, values: new Map<string, Record<string, unknown>>() };
    this.items.push(item);
    return item;
  }

  async handle(request: IncomingMessage, response: ServerResponse): Promise<void> {
    if (request.headers.authorization !== `Bearer ${token}` || new URL(request.url ?? '/', 'http://127.0.0.1').pathname !== '/graphql') { response.writeHead(401).end(); return; }
    this.requestCount++;
    let raw = '';
    for await (const chunk of request) raw += String(chunk);
    const { query, variables } = JSON.parse(raw) as { query: string; variables: Record<string, unknown> };
    const headers = { 'Content-Type': 'application/json', 'X-OAuth-Scopes': 'project, repo' };
    const send = (data: unknown) => response.writeHead(200, headers).end(JSON.stringify({ data }));
    if (query.includes('addProjectV2ItemById')) { send({ addProjectV2ItemById: { item: { id: this.addItem(String(variables.contentId)).id } } }); return; }
    if (query.includes('resource(url: $url)')) { send({ repositoryOwner: { projectV2: { id: projectId } }, resource: { __typename: 'Issue', id: 'I_issue42' } }); return; }
    if (query.includes('fields(first: 100)')) {
      const item = this.items.find(candidate => candidate.id === variables.itemId);
      send({ repositoryOwner: { projectV2: { id: projectId, fields: { nodes: fields } } }, node: item ? { id: item.id, project: { id: projectId } } : {} });
      return;
    }
    if (query.includes('clearProjectV2ItemFieldValue') || query.includes('updateProjectV2ItemFieldValue')) {
      const item = this.items.find(candidate => candidate.id === variables.itemId)!;
      const fieldId = String(variables.fieldId);
      const mutation = query.includes('clearProjectV2ItemFieldValue') ? 'clearProjectV2ItemFieldValue' : 'updateProjectV2ItemFieldValue';
      if (mutation === 'clearProjectV2ItemFieldValue') { this.clears++; item.values.delete(fieldId); }
      else {
        this.sentFieldValues.push(JSON.stringify(variables.value));
        item.values.set(fieldId, fieldValue(fieldId, variables.value as Record<string, unknown>));
      }
      if (this.failFieldUpdates > 0) { this.failFieldUpdates--; response.writeHead(502, headers).end(); return; }
      send({ [mutation]: { projectV2Item: { id: item.id } } });
      return;
    }
    if (query.includes('items(first: $first')) {
      const start = variables.after ? Number(String(variables.after).replace('cursor-', '')) : 0;
      const end = Math.min(start + Number(variables.first), this.items.length);
      const nodes = this.items.slice(start, end).map(item => ({
        id: item.id, type: 'ISSUE', isArchived: false, updatedAt: '2026-03-06T11:30:00Z',
        content: { __typename: 'Issue', id: item.contentId, number: 42, url: issueUrl, title: 'Crash when saving an empty draft', state: 'OPEN', repository: { nameWithOwner: 'octocat/hello-world' } },
        fieldValues: { pageInfo: { hasNextPage: false }, nodes: [
          { __typename: 'ProjectV2ItemFieldTextValue', text: 'Crash when saving an empty draft', field: { id: 'PVTF_title', name: 'Title' } },
          ...fields.flatMap(field => item.values.has(field.id) ? [item.values.get(field.id)!] : []),
        ] },
      }));
      send({ repositoryOwner: { projectV2: { id: projectId, items: { pageInfo: { hasNextPage: end < this.items.length, endCursor: `cursor-${end}` }, nodes } } } });
      return;
    }
    response.writeHead(400, headers).end();
  }
}

// Render a stored value as GitHub lists it on an item.
function fieldValue(fieldId: string, value: Record<string, unknown>): Record<string, unknown> {
  const field = fields.find(candidate => candidate.id === fieldId)!;
  const reference = { id: fieldId, name: field.name };
  if (value.singleSelectOptionId) return { __typename: 'ProjectV2ItemFieldSingleSelectValue', name: field.options!.find(option => option.id === value.singleSelectOptionId)!.name, optionId: value.singleSelectOptionId, field: reference };
  if (value.number !== undefined) return { __typename: 'ProjectV2ItemFieldNumberValue', number: value.number, field: reference };
  if (value.date) return { __typename: 'ProjectV2ItemFieldDateValue', date: value.date, field: reference };
  return { __typename: 'ProjectV2ItemFieldTextValue', text: value.text, field: reference };
}

const request: ProjectItemsInput = { owner: 'octo-org', projectNumber: 7, contentUrl: issueUrl };
let directory = '';
let dexAddress = '';
beforeAll(async () => {
  dexAddress = process.env.DEX_FLOW_SERVICE_ADDRESS ?? '';
  if (!dexAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  directory = await mkdtemp(join(tmpdir(), 'dex-github-project-items-'));
});
afterAll(async () => { if (directory) await rm(directory, { recursive: true, force: true }); });

async function runProjectItems(provider: ProjectProvider, authMethodId: string, input: ProjectItemsInput) {
  const server = createServer((incoming, response) => { void provider.handle(incoming, response); });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const address = server.address();
  if (!address || typeof address === 'string') throw new Error('GitHub stand-in port unavailable');
  const cache = openBlobCache({ directory: join(directory, randomUUID()), maxBytes: 64 * 1024 * 1024 });
  const connection = { provider: 'github', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[connection, { authMethodId, accessToken: new SecretString(token), oauthClientId: 'client-id', oauthClientSecret: new SecretString('client-secret') }]]);
  const flow = new ProjectItemsFlow(newConnection(new GitHubClient({ baseUrl: `http://127.0.0.1:${address.port}` }, credentials), connection));
  const registry = new Registry([flow]);
  const worker = new Worker(registry, cache, { serverAddress: dexAddress });
  const client = new Client(registry, cache, { serverAddress: dexAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    const flowId = `github-project-items-${randomUUID()}`;
    await client.startFlow(flow, flowId, input);
    return await client.waitForFlow(flowId, 90_000);
  } finally {
    await client.close(); await worker.close(); cache.close();
    await new Promise<void>(resolve => server.close(() => resolve()));
  }
}

it('adds the issue, sets four fields by name, and reads the item back from the second page', async () => {
  const provider = new ProjectProvider();
  for (let index = 0; index < 60; index++) provider.addItem(`I_existing${index}`);
  const result = await runProjectItems(provider, ProjectsAuthMethodID, { ...request, fieldUpdates: [
    { fieldName: 'Status', singleSelectOptionName: 'In progress' }, { fieldName: 'Estimate', number: 3.5 },
    { fieldName: 'Target date', date: '2026-04-30' }, { fieldName: 'Notes', text: 'Needs a design review' },
  ] });
  expect(result.status, result.errorMessage).toBe('completed');
  const report = result.singleOutput<ProjectItemsReport>();
  expect(report.status).toBe('completed');
  expect(report.addedItem?.itemId).toBe('PVTI_item61');
  expect(report.updatedFields).toHaveLength(4);
  expect(report.updatedFields[0]?.singleSelectOptionId).toBe('47fc9ee4');
  expect(report.itemPagesRead).toBe(2);
  expect(report.item?.fieldValues).toEqual([
    { fieldId: 'PVTF_title', fieldName: 'Title', kind: 'text', text: 'Crash when saving an empty draft' },
    { fieldId: 'PVTSSF_status', fieldName: 'Status', kind: 'singleSelect', singleSelectOptionName: 'In progress', singleSelectOptionId: '47fc9ee4' },
    { fieldId: 'PVTF_estimate', fieldName: 'Estimate', kind: 'number', number: 3.5 },
    { fieldId: 'PVTF_target', fieldName: 'Target date', kind: 'date', date: '2026-04-30' },
    { fieldId: 'PVTF_notes', fieldName: 'Notes', kind: 'text', text: 'Needs a design review' },
  ]);
  const repeated = await runProjectItems(provider, ProjectsAuthMethodID, request);
  expect(repeated.singleOutput<ProjectItemsReport>().addedItem?.itemId).toBe('PVTI_item61');
  expect(provider.items).toHaveLength(61);
  expect(JSON.stringify(report)).not.toContain(token);
}, 120_000);

it('sends the same value again after a field update answered with 502', async () => {
  const provider = new ProjectProvider();
  provider.failFieldUpdates = 1;
  const result = await runProjectItems(provider, ProjectsAuthMethodID, { ...request, fieldUpdates: [{ fieldName: 'Status', singleSelectOptionName: 'Done' }] });
  expect(result.status, result.errorMessage).toBe('completed');
  expect(provider.sentFieldValues).toEqual(['{"singleSelectOptionId":"98236657"}', '{"singleSelectOptionId":"98236657"}']);
  expect(result.singleOutput<ProjectItemsReport>().item?.fieldValues?.[1]).toMatchObject({ singleSelectOptionName: 'Done' });
}, 120_000);

it('fails on an unknown field without writing', async () => {
  const provider = new ProjectProvider();
  const result = await runProjectItems(provider, ProjectsAuthMethodID, { ...request, fieldUpdates: [{ fieldName: 'Stage', clear: true }] });
  expect(result.status).toBe('failed');
  expect(result.errorMessage).toContain('fieldNotFound');
  expect(provider.sentFieldValues).toHaveLength(0);
  expect(provider.clears).toBe(0);
}, 120_000);

it('fails on a repository connection without calling GitHub', async () => {
  const provider = new ProjectProvider();
  const result = await runProjectItems(provider, RepositoryAuthMethodID, request);
  expect(result.status).toBe('failed');
  expect(result.errorMessage).toContain('insufficientScope');
  expect(provider.requestCount).toBe(0);
}, 120_000);
