// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { expect, it } from 'vitest';
import { SecretString, StaticCredentialProvider, type Call } from '@superdurable/connectors-sdk';
import type { ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { GitHubClient, ProjectsAuthMethodID, RepositoryAuthMethodID } from '../src/client.js';

const connection = { provider: 'github', name: 'github' };
const projectId = 'PVT_kwDOAbCdEs4AAAAB';
const itemId = 'PVTI_lADOAbCdEs4AAAABzgAAAAE';
const fieldsAnswer = {
  repositoryOwner: { projectV2: { id: projectId, fields: { nodes: [
    { id: 'PVTF_title', name: 'Title', dataType: 'TITLE' },
    { id: 'PVTSSF_status', name: 'Status', dataType: 'SINGLE_SELECT', options: [{ id: '47fc9ee4', name: 'In progress' }] },
    { id: 'PVTF_estimate', name: 'Estimate', dataType: 'NUMBER' },
    { id: 'PVTIF_iteration', name: 'Iteration', dataType: 'ITERATION' },
  ] } } },
  node: { id: itemId, project: { id: projectId } },
};

interface SentRequest { url: string; query: string; variables: Record<string, unknown> }

function projectClient(answers: unknown[], sent: SentRequest[], options: { baseUrl?: string; authMethodId?: string } = {}): GitHubClient {
  const credentials = new StaticCredentialProvider([[connection, { authMethodId: options.authMethodId ?? ProjectsAuthMethodID, accessToken: new SecretString('token'), oauthClientId: 'id', oauthClientSecret: new SecretString('secret') }]]);
  const send = async (request: ProviderRequest) => {
    const body = JSON.parse(new TextDecoder().decode(request.body as Uint8Array)) as { query: string; variables: Record<string, unknown> };
    sent.push({ url: request.url, ...body });
    return { status: 200, headers: { 'x-oauth-scopes': 'project, repo' }, body: new TextEncoder().encode(JSON.stringify({ data: answers.shift() })) };
  };
  return new GitHubClient({ baseUrl: options.baseUrl ?? 'http://127.0.0.1:12345' }, credentials, { send });
}

function call(operationId: string): Call {
  return { id: '6bad0455-f487-5971-bfbd-2803fc3ed716', connection, operation: { connectorId: 'github', operationId }, context: { cancellationSignal: new AbortController().signal } } as unknown as Call;
}

it('sends GraphQL beside a GitHub Enterprise Server /api/v3 base URL', async () => {
  const sent: SentRequest[] = [];
  const github = projectClient([
    { repositoryOwner: { projectV2: { id: projectId } }, node: { __typename: 'PullRequest', id: 'PR_kwDOAbCdEs5abcde' } },
    { addProjectV2ItemById: { item: { id: itemId } } },
  ], sent, { baseUrl: 'https://github.example.com/api/v3' });
  const attempt = await github.addProjectItem().invoke(call('addProjectItem'), { owner: 'octocat', projectNumber: 1, contentNodeId: 'PR_kwDOAbCdEs5abcde' });
  expect(attempt).toMatchObject({ kind: 'branch', branch: 'added', value: { projectId, itemId, contentNodeId: 'PR_kwDOAbCdEs5abcde' } });
  expect(sent.map(request => request.url)).toEqual(['https://github.example.com/api/graphql', 'https://github.example.com/api/graphql']);
});

it('resolves a single select option by name and rejects an unknown field, option, or kind before writing', async () => {
  const sent: SentRequest[] = [];
  const github = projectClient([fieldsAnswer, { updateProjectV2ItemFieldValue: { projectV2Item: { id: itemId } } }], sent);
  const updated = await github.setProjectItemField().invoke(call('setProjectItemField'), { owner: 'octocat', projectNumber: 1, itemId, fieldName: ' Status ', singleSelectOptionName: 'In progress' });
  expect(updated).toMatchObject({ kind: 'branch', branch: 'updated', value: { itemId, fieldName: 'Status', projectId, fieldId: 'PVTSSF_status', fieldKind: 'singleSelect', singleSelectOptionId: '47fc9ee4', cleared: false } });
  expect(sent[1]?.variables.value).toEqual({ singleSelectOptionId: '47fc9ee4' });
  for (const [input, branch] of [
    [{ fieldName: 'Stage', clear: true }, 'fieldNotFound'],
    [{ fieldName: 'Status', singleSelectOptionName: 'Blocked' }, 'optionNotFound'],
    [{ fieldName: 'Estimate', text: 'three' }, 'fieldTypeMismatch'],
    [{ fieldName: 'Iteration', date: '2026-03-02' }, 'fieldTypeMismatch'],
    [{ fieldName: 'Title', clear: true }, 'fieldTypeMismatch'],
  ] as const) {
    const refused: SentRequest[] = [];
    const attempt = await projectClient([fieldsAnswer], refused).setProjectItemField().invoke(call('setProjectItemField'), { owner: 'octocat', projectNumber: 1, itemId, ...input });
    expect(attempt).toMatchObject({ kind: 'branch', branch });
    expect(refused).toHaveLength(1);
  }
});

it('selects defect for invalid input and insufficientScope for another method without calling GitHub', async () => {
  for (const input of [
    { owner: 'octocat', projectNumber: 1, itemId, fieldName: 'Status' },
    { owner: 'octocat', projectNumber: 1, itemId, fieldName: 'Status', text: 'x', clear: true },
    { owner: 'octocat', projectNumber: 1, itemId, fieldName: 'Target date', date: '2026-02-30' },
    { owner: 'octocat', projectNumber: 0, itemId, fieldName: 'Status', clear: true },
  ]) {
    const sent: SentRequest[] = [];
    expect(await projectClient([], sent).setProjectItemField().invoke(call('setProjectItemField'), input)).toMatchObject({ kind: 'branch', branch: 'defect' });
    expect(sent).toHaveLength(0);
  }
  const sent: SentRequest[] = [];
  const github = projectClient([], sent, { authMethodId: RepositoryAuthMethodID });
  expect(await github.addProjectItem().invoke(call('addProjectItem'), { owner: 'octocat', projectNumber: 1, contentNodeId: 'I_x' })).toMatchObject({ kind: 'branch', branch: 'insufficientScope' });
  expect(await github.listProjectItems().invoke(call('listProjectItems'), { owner: 'octocat', projectNumber: 1 })).toMatchObject({ kind: 'branch', branch: 'insufficientScope' });
  expect(sent).toHaveLength(0);
});

it('retries an answer of the wrong shape after a possible write', async () => {
  const github = projectClient([fieldsAnswer, { updateProjectV2ItemFieldValue: { projectV2Item: { id: 42 } } }], []);
  const attempt = await github.setProjectItemField().invoke(call('setProjectItemField'), { owner: 'octocat', projectNumber: 1, itemId, fieldName: 'Estimate', number: 3 });
  expect(attempt).toMatchObject({ kind: 'retry', failure: { kind: 'PROTOCOL' } });
});
