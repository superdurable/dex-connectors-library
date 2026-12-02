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
import * as sentry from '../../src/index.js';
import { ConnectionName } from '../../examples/issue-review/flow/workflow.js';
import * as flows from '../../examples/issue-review/operations.js';

it('runs Sentry operations through Dex and limits creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/sentry/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture, { exactIntegerInputs: operation => operation === 'updateProject' }).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'sentry', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('test-secret-token') }]]);
  const provider = new sentry.SentryClient({ baseUrl: 'http://127.0.0.1:8848' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = sentry.newConnection(provider, reference);
  const createTeam = new flows.CreateTeamFlow(connection);
  const getTeam = new flows.GetTeamFlow(connection);
  const listTeams = new flows.ListTeamsFlow(connection);
  const updateTeam = new flows.UpdateTeamFlow(connection);
  const deleteTeam = new flows.DeleteTeamFlow(connection);
  const createRelease = new flows.CreateReleaseFlow(connection);
  const getRelease = new flows.GetReleaseFlow(connection);
  const listReleases = new flows.ListReleasesFlow(connection);
  const updateRelease = new flows.UpdateReleaseFlow(connection);
  const deleteRelease = new flows.DeleteReleaseFlow(connection);
  const createProject = new flows.CreateProjectFlow(connection);
  const assignIssue = new flows.AssignIssueFlow(connection);
  const deleteIssue = new flows.DeleteIssueFlow(connection);
  const renameProject = new flows.RenameProjectFlow(connection);
  const deleteProject = new flows.DeleteProjectFlow(connection);
  const listIssueEvents = new flows.ListIssueEventsFlow(connection);
  const getIssueEvent = new flows.GetIssueEventFlow(connection);
  const listProjects = new flows.ListProjectsFlow(connection);
  const getProject = new flows.GetProjectFlow(connection);
  const listOrganizations = new flows.ListOrganizationsFlow(connection);
  const createOrganization = new flows.CreateOrganizationFlow(connection);
  const getOrganization = new flows.GetOrganizationFlow(connection);
  const updateOrganization = new flows.UpdateOrganizationFlow(connection);
  const updateIssue = new flows.UpdateIssueFlow(connection);
  const updateProject = new flows.UpdateProjectFlow(connection);
  const listProjectEvents = new flows.ListProjectEventsFlow(connection);
  const getProjectEvent = new flows.GetProjectEventFlow(connection);
  const registry = new Registry([
    createTeam,
    getTeam,
    listTeams,
    updateTeam,
    deleteTeam,
    createRelease,
    getRelease,
    listReleases,
    updateRelease,
    deleteRelease,
    createProject,
    assignIssue,
    deleteIssue,
    renameProject,
    deleteProject,
    listIssueEvents,
    getIssueEvent,
    listProjects,
    getProject,
    listOrganizations,
    createOrganization,
    getOrganization,
    updateOrganization,
    updateIssue,
    updateProject,
    listProjectEvents,
    getProjectEvent,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-sentry-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, createTeam, sentry.CreateTeamInputSchema.parse, byName.get('createTeam-success')!);
    await verify(client, getTeam, sentry.GetTeamInputSchema.parse, byName.get('getTeam-success')!);
    await verify(client, listTeams, sentry.ListTeamsInputSchema.parse, byName.get('listTeams-success')!);
    await verify(client, updateTeam, sentry.UpdateTeamInputSchema.parse, byName.get('updateTeam-success')!);
    await verify(client, deleteTeam, sentry.DeleteTeamInputSchema.parse, byName.get('deleteTeam-success')!);
    await verify(client, createRelease, sentry.CreateReleaseInputSchema.parse, byName.get('createRelease-success')!);
    await verify(client, getRelease, sentry.GetReleaseInputSchema.parse, byName.get('getRelease-success')!);
    await verify(client, listReleases, sentry.ListReleasesInputSchema.parse, byName.get('listReleases-success')!);
    await verify(client, updateRelease, sentry.UpdateReleaseInputSchema.parse, byName.get('updateRelease-success')!);
    await verify(client, deleteRelease, sentry.DeleteReleaseInputSchema.parse, byName.get('deleteRelease-success')!);
    await verify(client, createProject, sentry.CreateProjectInputSchema.parse, byName.get('createProject-success')!);
    await verify(client, assignIssue, sentry.AssignIssueInputSchema.parse, byName.get('assignIssue-success')!);
    await verify(client, deleteIssue, sentry.DeleteIssueInputSchema.parse, byName.get('deleteIssue-success')!);
    await verify(client, renameProject, sentry.RenameProjectInputSchema.parse, byName.get('renameProject-success')!);
    await verify(client, deleteProject, sentry.DeleteProjectInputSchema.parse, byName.get('deleteProject-success')!);
    await verify(client, listIssueEvents, sentry.ListIssueEventsInputSchema.parse, byName.get('listIssueEvents-success')!);
    await verify(client, getIssueEvent, sentry.GetIssueEventInputSchema.parse, byName.get('getIssueEvent-success')!);
    await verify(client, listProjects, sentry.ListProjectsInputSchema.parse, byName.get('listProjects-success')!);
    await verify(client, getProject, sentry.GetProjectInputSchema.parse, byName.get('getProject-success')!);
    await verify(client, listOrganizations, sentry.ListOrganizationsInputSchema.parse, byName.get('listOrganizations-success')!);
    await verify(client, createOrganization, sentry.CreateOrganizationInputSchema.parse, byName.get('createOrganization-success')!);
    await verify(client, getOrganization, sentry.GetOrganizationInputSchema.parse, byName.get('getOrganization-success')!);
    await verify(client, updateOrganization, sentry.UpdateOrganizationInputSchema.parse, byName.get('updateOrganization-success')!);
    await verify(client, updateIssue, sentry.UpdateIssueInputSchema.parse, byName.get('updateIssue-success')!);
    await verify(client, updateProject, sentry.UpdateProjectInputSchema.parse, byName.get('updateProject-success')!);
    await verify(client, listProjectEvents, sentry.ListProjectEventsInputSchema.parse, byName.get('listProjectEvents-success')!);
    await verify(client, getProjectEvent, sentry.GetProjectEventInputSchema.parse, byName.get('getProjectEvent-success')!);

    await verify(client, updateProject, sentry.UpdateProjectInputSchema.parse, byName.get('updateProject-exact-digest-delays')!);

    const created = byName.get('createProject-success')!;
    const unavailable = { ...byName.get('createProject-5xx')!.exchanges[0]!, status: 503 };
    await verify(client, createProject, sentry.CreateProjectInputSchema.parse, {
      ...created, name: 'createProject-retried', exchanges: [unavailable, ...created.exchanges],
      expected: { ...created.expected, requestCount: 2 },
    });
    await verifyUncertain(client, createProject, sentry.CreateProjectInputSchema.parse, byName.get('createProject-send-cap')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `sentry-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `sentry-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
