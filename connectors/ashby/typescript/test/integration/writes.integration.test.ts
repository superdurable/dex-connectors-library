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
import * as flows from '../../examples/candidate-inspection/writes.js';

it('runs Ashby repeat-safe writes through a real Dex Worker', async () => {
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
  const submitApplicationFeedback = new flows.SubmitApplicationFeedbackFlow(connection);
  const cancelInterviewSchedule = new flows.CancelInterviewScheduleFlow(connection);
  const cancelInterviewEvent = new flows.CancelInterviewEventFlow(connection);
  const transferApplication = new flows.TransferApplicationFlow(connection);
  const setApplicationSource = new flows.SetApplicationSourceFlow(connection);
  const deleteApplication = new flows.DeleteApplicationFlow(connection);
  const updateJobTitle = new flows.UpdateJobTitleFlow(connection);
  const setJobStatus = new flows.SetJobStatusFlow(connection);
  const addCandidateProject = new flows.AddCandidateProjectFlow(connection);
  const removeCandidateProject = new flows.RemoveCandidateProjectFlow(connection);
  const addCandidateTag = new flows.AddCandidateTagFlow(connection);
  const removeCandidateTag = new flows.RemoveCandidateTagFlow(connection);
  const updateCandidate = new flows.UpdateCandidateFlow(connection);
  const registry = new Registry([
    submitApplicationFeedback,
    cancelInterviewSchedule,
    cancelInterviewEvent,
    transferApplication,
    setApplicationSource,
    deleteApplication,
    updateJobTitle,
    setJobStatus,
    addCandidateProject,
    removeCandidateProject,
    addCandidateTag,
    removeCandidateTag,
    updateCandidate,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-ashby-writes-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(submitApplicationFeedback, ashby.SubmitApplicationFeedbackInputSchema.parse, byName.get('submitApplicationFeedback-structuredValue')!);
    await verify(cancelInterviewSchedule, ashby.CancelInterviewScheduleInputSchema.parse, byName.get('cancelInterviewSchedule-cancelled')!);
    await verify(cancelInterviewEvent, ashby.CancelInterviewEventInputSchema.parse, byName.get('cancelInterviewEvent-cancelled')!);
    await verify(transferApplication, ashby.TransferApplicationInputSchema.parse, byName.get('transferApplication-transferred')!);
    await verify(setApplicationSource, ashby.SetApplicationSourceInputSchema.parse, byName.get('setApplicationSource-set')!);
    await verify(deleteApplication, ashby.DeleteApplicationInputSchema.parse, byName.get('deleteApplication-deleted')!);
    await verify(updateJobTitle, ashby.UpdateJobTitleInputSchema.parse, byName.get('updateJobTitle-updated')!);
    await verify(setJobStatus, ashby.SetJobStatusInputSchema.parse, byName.get('setJobStatus-set')!);
    await verify(addCandidateProject, ashby.CandidateProjectInputSchema.parse, byName.get('addCandidateProject-added')!);
    await verify(removeCandidateProject, ashby.CandidateProjectInputSchema.parse, byName.get('removeCandidateProject-removed')!);
    await verify(addCandidateTag, ashby.CandidateTagInputSchema.parse, byName.get('addCandidateTag-success')!);
    await verify(removeCandidateTag, ashby.CandidateTagInputSchema.parse, byName.get('removeCandidateTag-success')!);
    await verify(updateCandidate, ashby.UpdateCandidateInputSchema.parse, byName.get('updateCandidate-updated')!);
    await verify(updateCandidate, ashby.UpdateCandidateInputSchema.parse, byName.get('updateCandidate-refusalThenConfirmed')!);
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
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
