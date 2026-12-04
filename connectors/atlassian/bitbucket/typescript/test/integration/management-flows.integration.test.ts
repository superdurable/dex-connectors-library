// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, StaticCredentialProvider } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as bitbucket from '../../src/index.js';
import { ConnectionName } from '../../examples/resource-read/flow/workflow.js';
import * as flows from '../../examples/resource-read/operations.js';

it('runs Bitbucket operations through Dex and limits creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../../conformance/connectors/atlassian/bitbucket/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture, { exactIntegerInputs: true }).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'bitbucket', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { accessToken: new SecretString('test-token') }]]);
  const provider = new bitbucket.BitbucketClient({ baseUrl: 'http://127.0.0.1:8848/2.0' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = bitbucket.newConnection(provider, reference);
  const listBranches = new flows.ListBranchesFlow(connection);
  const getBranch = new flows.GetBranchFlow(connection);
  const createBranch = new flows.CreateBranchFlow(connection);
  const deleteBranch = new flows.DeleteBranchFlow(connection);
  const listPullRequestComments = new flows.ListPullRequestCommentsFlow(connection);
  const getPullRequestComment = new flows.GetPullRequestCommentFlow(connection);
  const createPullRequestComment = new flows.CreatePullRequestCommentFlow(connection);
  const updatePullRequestComment = new flows.UpdatePullRequestCommentFlow(connection);
  const deletePullRequestComment = new flows.DeletePullRequestCommentFlow(connection);
  const resolvePullRequestComment = new flows.ResolvePullRequestCommentFlow(connection);
  const unresolvePullRequestComment = new flows.UnresolvePullRequestCommentFlow(connection);
  const createPullRequest = new flows.CreatePullRequestFlow(connection);
  const mergePullRequest = new flows.MergePullRequestFlow(connection);
  const declinePullRequest = new flows.DeclinePullRequestFlow(connection);
  const createRepository = new flows.CreateRepositoryFlow(connection);
  const updateRepository = new flows.UpdateRepositoryFlow(connection);
  const deleteRepository = new flows.DeleteRepositoryFlow(connection);
  const getRepository = new flows.GetRepositoryFlow(connection);
  const getPullRequest = new flows.GetPullRequestFlow(connection);
  const updatePullRequestTitle = new flows.UpdatePullRequestTitleFlow(connection);
  const registry = new Registry([
    listBranches,
    getBranch,
    createBranch,
    deleteBranch,
    listPullRequestComments,
    getPullRequestComment,
    createPullRequestComment,
    updatePullRequestComment,
    deletePullRequestComment,
    resolvePullRequestComment,
    unresolvePullRequestComment,
    createPullRequest,
    mergePullRequest,
    declinePullRequest,
    createRepository,
    updateRepository,
    deleteRepository,
    getRepository,
    getPullRequest,
    updatePullRequestTitle,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-bitbucket-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, listBranches, bitbucket.ListBranchesInputSchema.parse, byName.get('listBranches-listed')!);
    await verify(client, getBranch, bitbucket.BranchRefInputSchema.parse, byName.get('getBranch-found')!);
    await verify(client, createBranch, bitbucket.CreateBranchInputSchema.parse, byName.get('createBranch-created')!);
    await verify(client, deleteBranch, bitbucket.BranchRefInputSchema.parse, byName.get('deleteBranch-deleted')!);
    await verify(client, listPullRequestComments, bitbucket.PullRequestActionInputSchema.parse, byName.get('listPullRequestComments-listed')!);
    await verify(client, getPullRequestComment, bitbucket.PullRequestCommentIDInputSchema.parse, byName.get('getPullRequestComment-found')!);
    await verify(client, createPullRequestComment, bitbucket.CreatePullRequestCommentInputSchema.parse, byName.get('createPullRequestComment-created')!);
    await verify(client, updatePullRequestComment, bitbucket.UpdatePullRequestCommentInputSchema.parse, byName.get('updatePullRequestComment-updated')!);
    await verify(client, deletePullRequestComment, bitbucket.PullRequestCommentIDInputSchema.parse, byName.get('deletePullRequestComment-deleted')!);
    await verify(client, resolvePullRequestComment, bitbucket.PullRequestCommentIDInputSchema.parse, byName.get('resolvePullRequestComment-noContentConfirmed')!);
    await verify(client, unresolvePullRequestComment, bitbucket.PullRequestCommentIDInputSchema.parse, byName.get('unresolvePullRequestComment-noContentConfirmed')!);
    await verify(client, createPullRequest, bitbucket.CreatePullRequestInputSchema.parse, byName.get('createPullRequest-created')!);
    await verify(client, mergePullRequest, bitbucket.PullRequestActionInputSchema.parse, byName.get('mergePullRequest-conflictConfirmed')!);
    await verify(client, declinePullRequest, bitbucket.PullRequestActionInputSchema.parse, byName.get('declinePullRequest-conflictConfirmed')!);
    await verify(client, createRepository, bitbucket.CreateRepositoryInputSchema.parse, byName.get('createRepository-created')!);
    await verify(client, updateRepository, bitbucket.UpdateRepositoryInputSchema.parse, byName.get('updateRepository-updated')!);
    await verify(client, deleteRepository, bitbucket.DeleteRepositoryInputSchema.parse, byName.get('deleteRepository-confirmed-204')!);
    await verify(client, getRepository, bitbucket.GetRepositoryInputSchema.parse, byName.get('getRepository-success')!);
    await verify(client, getPullRequest, bitbucket.GetPullRequestInputSchema.parse, byName.get('getPullRequest-success')!);
    await verify(client, updatePullRequestTitle, bitbucket.UpdatePullRequestTitleInputSchema.parse, byName.get('updatePullRequestTitle-success')!);

    await verify(client, getPullRequest, bitbucket.GetPullRequestInputSchema.parse,
      byName.get('getPullRequest-exact-int64')!);
    await verify(client, updatePullRequestComment, bitbucket.UpdatePullRequestCommentInputSchema.parse,
      byName.get('updatePullRequestComment-exact-int64')!);

    const created = byName.get('createPullRequestComment-created')!;
    const unavailable = byName.get('createPullRequestComment-unavailable')!.exchanges[0]!;
    await verify(client, createPullRequestComment, bitbucket.CreatePullRequestCommentInputSchema.parse, {
      ...created, name: 'createPullRequestComment-retried',
      exchanges: [{ ...unavailable, status: 503 }, ...created.exchanges],
      expected: { ...created.expected, requestCount: 2 },
    });
    const uncertain = byName.get('createPullRequestComment-uncertain')!;
    await verifyUncertain(client, createPullRequestComment, bitbucket.CreatePullRequestCommentInputSchema.parse, {
      ...uncertain, exchanges: [unavailable, unavailable, unavailable],
      expected: { ...uncertain.expected, requestCount: 3 },
    });
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `bitbucket-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    const expected = scenario.recordedOutputJSON
      ? bitbucket.parseExactIntegerJSON(scenario.recordedOutputJSON) : scenario.expected.output;
    expect(result.singleOutput(bitbucket.exactIntegerJSONCodec<unknown>())).toEqual(expected);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `bitbucket-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
