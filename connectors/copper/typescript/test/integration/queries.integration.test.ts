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
import * as copper from '../../src/index.js';
import { ConnectionName } from '../../examples/lead-status-discovery/flow.js';
import * as flows from '../../examples/lead-status-discovery/operations.js';

it('runs Copper reads through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/copper/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'copper', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('test-token'), userEmail: new SecretString('user@example.com') }]]);
  const provider = new copper.CopperClient({ baseUrl: 'http://127.0.0.1:8848/developer_api/v1' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = copper.newConnection(provider, reference);
  const getCompany = new flows.GetCompanyFlow(connection);
  const listCompanies = new flows.ListCompaniesFlow(connection);
  const getPerson = new flows.GetPersonFlow(connection);
  const listPeople = new flows.ListPeopleFlow(connection);
  const listCustomerSources = new flows.ListCustomerSourcesFlow(connection);
  const listUsers = new flows.ListUsersFlow(connection);
  const listTasks = new flows.ListTasksFlow(connection);
  const getTask = new flows.GetTaskFlow(connection);
  const listProjects = new flows.ListProjectsFlow(connection);
  const getProject = new flows.GetProjectFlow(connection);
  const listOpportunities = new flows.ListOpportunitiesFlow(connection);
  const getOpportunity = new flows.GetOpportunityFlow(connection);
  const listLeads = new flows.ListLeadsFlow(connection);
  const registry = new Registry([
    getCompany,
    listCompanies,
    getPerson,
    listPeople,
    listCustomerSources,
    listUsers,
    listTasks,
    getTask,
    listProjects,
    getProject,
    listOpportunities,
    getOpportunity,
    listLeads,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-copper-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(getCompany, copper.GetCompanyInputSchema.parse, byName.get('getCompany-success')!);
    await verify(listCompanies, copper.ListCompaniesInputSchema.parse, byName.get('listCompanies-success')!);
    await verify(getPerson, copper.GetPersonInputSchema.parse, byName.get('getPerson-success')!);
    await verify(listPeople, copper.ListPeopleInputSchema.parse, byName.get('listPeople-success')!);
    await verify(listCustomerSources, copper.ListCustomerSourcesInputSchema.parse, byName.get('listCustomerSources-success')!);
    await verify(listUsers, copper.ListUsersInputSchema.parse, byName.get('listUsers-success')!);
    await verify(listTasks, copper.ListTasksInputSchema.parse, byName.get('listTasks-success')!);
    await verify(getTask, copper.GetTaskInputSchema.parse, byName.get('getTask-success')!);
    await verify(listProjects, copper.ListProjectsInputSchema.parse, byName.get('listProjects-success')!);
    await verify(getProject, copper.GetProjectInputSchema.parse, byName.get('getProject-success')!);
    await verify(listOpportunities, copper.ListOpportunitiesInputSchema.parse, byName.get('listOpportunities-success')!);
    await verify(getOpportunity, copper.GetOpportunityInputSchema.parse, byName.get('getOpportunity-success')!);
    await verify(listLeads, copper.ListLeadsInputSchema.parse, byName.get('listLeads-success')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/developer_api/v1');
    const id = `copper-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
