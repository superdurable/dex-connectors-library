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
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as lever from '../../src/index.js';
import { ConnectionName } from '../../examples/opportunity-inspection/flow.js';
import * as flows from '../../examples/opportunity-inspection/operations.js';

it('runs Lever reads through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/lever/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'lever', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('sample-lever-api-key') }]]);
  const provider = new lever.LeverClient({ baseUrl: 'http://127.0.0.1:8848/api' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = lever.newConnection(provider, reference);
  const listOpportunities = new flows.ListOpportunitiesFlow(connection);
  const getPosting = new flows.GetPostingFlow(connection);
  const listPostings = new flows.ListPostingsFlow(connection);
  const getNote = new flows.GetNoteFlow(connection);
  const listNotes = new flows.ListNotesFlow(connection);
  const getInterview = new flows.GetInterviewFlow(connection);
  const listInterviews = new flows.ListInterviewsFlow(connection);
  const getUser = new flows.GetUserFlow(connection);
  const listUsers = new flows.ListUsersFlow(connection);
  const registry = new Registry([
    listOpportunities,
    getPosting,
    listPostings,
    getNote,
    listNotes,
    getInterview,
    listInterviews,
    getUser,
    listUsers,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-lever-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(listOpportunities, lever.ListOpportunitiesInputSchema.parse, byName.get('listOpportunities-listed')!);
    await verify(getPosting, lever.GetPostingInputSchema.parse, byName.get('getPosting-found')!);
    await verify(listPostings, lever.ListPostingsInputSchema.parse, byName.get('listPostings-listed')!);
    await verify(getNote, lever.GetNoteInputSchema.parse, byName.get('getNote-found')!);
    await verify(listNotes, lever.ListNotesInputSchema.parse, byName.get('listNotes-listed')!);
    await verify(getInterview, lever.GetInterviewInputSchema.parse, byName.get('getInterview-found')!);
    await verify(listInterviews, lever.ListInterviewsInputSchema.parse, byName.get('listInterviews-listed')!);
    await verify(getUser, lever.GetUserInputSchema.parse, byName.get('getUser-found')!);
    await verify(listUsers, lever.ListUsersInputSchema.parse, byName.get('listUsers-listed')!);
    await verify(getNote, lever.GetNoteInputSchema.parse, byName.get('getNote-exact-created-at')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/api');
    const id = `lever-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    const expected = scenario.recordedOutputJSON
      ? lever.parseExactIntegerJSON(scenario.recordedOutputJSON) : scenario.expected.output;
    expect(result.singleOutput(lever.exactIntegerJSONCodec<unknown>())).toEqual(expected);
  }

}, 120_000);
