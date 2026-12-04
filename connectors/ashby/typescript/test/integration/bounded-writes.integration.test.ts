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
import * as ashby from '../../src/index.js';
import { ConnectionName } from '../../examples/candidate-inspection/flow.js';
import * as flows from '../../examples/candidate-inspection/bounded-writes.js';

it('runs Ashby bounded writes through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/ashby/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'ashby', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('sample-ashby-api-key') }]]);
  const provider = new ashby.AshbyClient({ baseUrl: 'http://127.0.0.1:8848/api' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = ashby.newConnection(provider, reference);
  const requestApplicationFeedback = new flows.RequestApplicationFeedbackFlow(connection);
  const createInterviewSchedule = new flows.CreateInterviewScheduleFlow(connection);
  const createApplication = new flows.CreateApplicationFlow(connection);
  const changeApplicationStage = new flows.ChangeApplicationStageFlow(connection);
  const createJob = new flows.CreateJobFlow(connection);
  const createCandidateNote = new flows.CreateCandidateNoteFlow(connection);
  const createCandidate = new flows.CreateCandidateFlow(connection);
  const registry = new Registry([
    requestApplicationFeedback,
    createInterviewSchedule,
    createApplication,
    changeApplicationStage,
    createJob,
    createCandidateNote,
    createCandidate,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-ashby-bounded-writes-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(requestApplicationFeedback, ashby.RequestApplicationFeedbackInputSchema.parse, byName.get('requestApplicationFeedback-requested')!);
    await verify(createInterviewSchedule, ashby.CreateInterviewScheduleInputSchema.parse, byName.get('createInterviewSchedule-nanosecondInterval')!);
    await verify(createApplication, ashby.CreateApplicationInputSchema.parse, byName.get('createApplication-created')!);
    await verify(changeApplicationStage, ashby.ChangeApplicationStageInputSchema.parse, byName.get('changeApplicationStage-changed')!);
    await verify(createJob, ashby.CreateJobInputSchema.parse, byName.get('createJob-created')!);
    await verify(createCandidateNote, ashby.CreateCandidateNoteInputSchema.parse, byName.get('createCandidateNote-created')!);
    await verify(createCandidate, ashby.CreateCandidateInputSchema.parse, byName.get('createCandidate-success')!);
    await verify(changeApplicationStage, ashby.ChangeApplicationStageInputSchema.parse, byName.get('changeApplicationStage-readBackAfterFailure')!);
    await verify(createCandidate, ashby.CreateCandidateInputSchema.parse, byName.get('createCandidate-reachesSendCap')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/api');
    const id = `ashby-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    if (scenario.expected.uncertain) {
      expect(result.status).toBe('failed');
      expect(result.errorMessage).toContain('uncertain');
      return;
    }
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
