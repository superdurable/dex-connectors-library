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
import * as flows from '../../examples/opportunity-inspection/write-flows.js';

it('runs Lever writes and enforces the create send cap through Dex', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/lever/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture, {
    exactIntegerInputs: operation => operation === 'updateInterview' || operation === 'createInterview',
  }).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'lever', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('sample-lever-api-key') }]]);
  const provider = new lever.LeverClient({ baseUrl: 'http://127.0.0.1:8848/api' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = lever.newConnection(provider, reference);
  const updateOpportunityStage = new flows.UpdateOpportunityStageFlow(connection);
  const setOpportunityArchiveState = new flows.SetOpportunityArchiveStateFlow(connection);
  const updatePosting = new flows.UpdatePostingFlow(connection);
  const updateNote = new flows.UpdateNoteFlow(connection);
  const deleteNote = new flows.DeleteNoteFlow(connection);
  const updateInterview = new flows.UpdateInterviewFlow(connection);
  const deleteInterview = new flows.DeleteInterviewFlow(connection);
  const updateUser = new flows.UpdateUserFlow(connection);
  const deactivateUser = new flows.DeactivateUserFlow(connection);
  const reactivateUser = new flows.ReactivateUserFlow(connection);
  const createOpportunity = new flows.CreateOpportunityFlow(connection);
  const createPosting = new flows.CreatePostingFlow(connection);
  const createNote = new flows.CreateNoteFlow(connection);
  const createInterview = new flows.CreateInterviewFlow(connection);
  const createUser = new flows.CreateUserFlow(connection);
  const registry = new Registry([
    updateOpportunityStage,
    setOpportunityArchiveState,
    updatePosting,
    updateNote,
    deleteNote,
    updateInterview,
    deleteInterview,
    updateUser,
    deactivateUser,
    reactivateUser,
    createOpportunity,
    createPosting,
    createNote,
    createInterview,
    createUser,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-lever-writes-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(updateOpportunityStage, lever.UpdateOpportunityStageInputSchema.parse, byName.get('updateOpportunityStage-updated')!);
    await verify(setOpportunityArchiveState, lever.SetOpportunityArchiveStateInputSchema.parse, byName.get('setOpportunityArchiveState-updated')!);
    await verify(updatePosting, lever.UpdatePostingInputSchema.parse, byName.get('updatePosting-updated')!);
    await verify(updateNote, lever.UpdateNoteInputSchema.parse, byName.get('updateNote-updated')!);
    await verify(deleteNote, lever.DeleteNoteInputSchema.parse, byName.get('deleteNote-deleted')!);
    await verify(updateInterview, lever.UpdateInterviewInputSchema.parse, byName.get('updateInterview-updated')!);
    await verify(deleteInterview, lever.DeleteInterviewInputSchema.parse, byName.get('deleteInterview-deleted')!);
    await verify(updateUser, lever.UpdateUserInputSchema.parse, byName.get('updateUser-updated')!);
    await verify(deactivateUser, lever.SetUserActivationInputSchema.parse, byName.get('deactivateUser-updated')!);
    await verify(reactivateUser, lever.SetUserActivationInputSchema.parse, byName.get('reactivateUser-updated')!);
    await verify(createOpportunity, lever.CreateOpportunityInputSchema.parse, byName.get('createOpportunity-created')!);
    await verify(createPosting, lever.CreatePostingInputSchema.parse, byName.get('createPosting-created')!);
    await verify(createNote, lever.CreateNoteInputSchema.parse, byName.get('createNote-created')!);
    await verify(createInterview, lever.CreateInterviewInputSchema.parse, byName.get('createInterview-created')!);
    await verify(createUser, lever.CreateUserInputSchema.parse, byName.get('createUser-created')!);

    await verify(updateOpportunityStage, lever.UpdateOpportunityStageInputSchema.parse, byName.get('updateOpportunityStage-already-applied')!);
    await verify(setOpportunityArchiveState, lever.SetOpportunityArchiveStateInputSchema.parse, byName.get('setOpportunityArchiveState-clear')!);
    await verify(reactivateUser, lever.SetUserActivationInputSchema.parse, byName.get('reactivateUser-conflict-read-back')!);
    await verify(updateInterview, lever.UpdateInterviewInputSchema.parse, byName.get('updateInterview-exact-date')!);
    await verify(createOpportunity, lever.CreateOpportunityInputSchema.parse, byName.get('createOpportunity-retry-503')!);

    const capped = byName.get('createOpportunity-sendCap')!;
    recorder = new ExchangeRecorder(capped, '/api');
    const flowID = `lever-typescript-create-cap-${randomUUID()}`;
    await client.startFlow(createOpportunity, flowID, lever.CreateOpportunityInputSchema.parse(capped.input));
    const result = await client.waitForFlow(flowID, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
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
