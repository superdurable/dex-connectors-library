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
import * as flows from '../../examples/candidate-inspection/reads.js';

it('runs Ashby reads through a real Dex Worker', async () => {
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
  const listApplicationFeedback = new flows.ListApplicationFeedbackFlow(connection);
  const listInterviews = new flows.ListInterviewsFlow(connection);
  const getInterview = new flows.GetInterviewFlow(connection);
  const listInterviewSchedules = new flows.ListInterviewSchedulesFlow(connection);
  const getInterviewSchedule = new flows.GetInterviewScheduleFlow(connection);
  const listApplications = new flows.ListApplicationsFlow(connection);
  const getApplication = new flows.GetApplicationFlow(connection);
  const listJobs = new flows.ListJobsFlow(connection);
  const getJob = new flows.GetJobFlow(connection);
  const searchJobs = new flows.SearchJobsFlow(connection);
  const listCandidateNotes = new flows.ListCandidateNotesFlow(connection);
  const listCandidateProjects = new flows.ListCandidateProjectsFlow(connection);
  const searchCandidates = new flows.SearchCandidatesFlow(connection);
  const listCandidates = new flows.ListCandidatesFlow(connection);
  const registry = new Registry([
    listApplicationFeedback,
    listInterviews,
    getInterview,
    listInterviewSchedules,
    getInterviewSchedule,
    listApplications,
    getApplication,
    listJobs,
    getJob,
    searchJobs,
    listCandidateNotes,
    listCandidateProjects,
    searchCandidates,
    listCandidates,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-ashby-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(listApplicationFeedback, ashby.ListApplicationFeedbackInputSchema.parse, byName.get('listApplicationFeedback-listed')!);
    await verify(listInterviews, ashby.ListInterviewsInputSchema.parse, byName.get('listInterviews-listed')!);
    await verify(getInterview, ashby.GetInterviewInputSchema.parse, byName.get('getInterview-found')!);
    await verify(listInterviewSchedules, ashby.ListInterviewSchedulesInputSchema.parse, byName.get('listInterviewSchedules-listed')!);
    await verify(getInterviewSchedule, ashby.GetInterviewScheduleInputSchema.parse, byName.get('getInterviewSchedule-found')!);
    await verify(listApplications, ashby.ListApplicationsInputSchema.parse, byName.get('listApplications-listed')!);
    await verify(getApplication, ashby.GetApplicationInputSchema.parse, byName.get('getApplication-found')!);
    await verify(listJobs, ashby.ListJobsInputSchema.parse, byName.get('listJobs-listed')!);
    await verify(getJob, ashby.GetJobInputSchema.parse, byName.get('getJob-found')!);
    await verify(searchJobs, ashby.SearchJobsInputSchema.parse, byName.get('searchJobs-found')!);
    await verify(listCandidateNotes, ashby.ListCandidateNotesInputSchema.parse, byName.get('listCandidateNotes-listed')!);
    await verify(listCandidateProjects, ashby.ListCandidateProjectsInputSchema.parse, byName.get('listCandidateProjects-listed')!);
    await verify(searchCandidates, ashby.SearchCandidatesInputSchema.parse, byName.get('searchCandidates-found')!);
    await verify(listCandidates, ashby.ListCandidatesInputSchema.parse, byName.get('listCandidates-multipleCandidatesWithoutTimestamps')!);
    await verify(listJobs, ashby.ListJobsInputSchema.parse, byName.get('listJobs-unavailableThenListed')!);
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
