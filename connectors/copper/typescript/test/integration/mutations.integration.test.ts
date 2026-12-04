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
import * as limitedFlows from '../../examples/lead-status-discovery/limited-flows.js';
import * as flows from '../../examples/lead-status-discovery/safe-flows.js';

it('runs Copper writes through a real Dex Worker', async () => {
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
  const updateCompany = new flows.UpdateCompanyFlow(connection);
  const deleteCompany = new flows.DeleteCompanyFlow(connection);
  const updatePerson = new flows.UpdatePersonFlow(connection);
  const deletePerson = new flows.DeletePersonFlow(connection);
  const updateTask = new flows.UpdateTaskFlow(connection);
  const deleteTask = new flows.DeleteTaskFlow(connection);
  const updateProject = new flows.UpdateProjectFlow(connection);
  const deleteProject = new flows.DeleteProjectFlow(connection);
  const updateOpportunity = new flows.UpdateOpportunityFlow(connection);
  const deleteOpportunity = new flows.DeleteOpportunityFlow(connection);
  const updateLead = new flows.UpdateLeadFlow(connection);
  const deleteLead = new flows.DeleteLeadFlow(connection);
  const createCompany = new limitedFlows.CreateCompanyFlow(connection);
  const createPerson = new limitedFlows.CreatePersonFlow(connection);
  const createTask = new limitedFlows.CreateTaskFlow(connection);
  const createProject = new limitedFlows.CreateProjectFlow(connection);
  const createOpportunity = new limitedFlows.CreateOpportunityFlow(connection);
  const createLead = new limitedFlows.CreateLeadFlow(connection);
  const registry = new Registry([
    updateCompany,
    deleteCompany,
    updatePerson,
    deletePerson,
    updateTask,
    deleteTask,
    updateProject,
    deleteProject,
    updateOpportunity,
    deleteOpportunity,
    updateLead,
    deleteLead,
    createCompany,
    createPerson,
    createTask,
    createProject,
    createOpportunity,
    createLead,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-copper-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(updateCompany, copper.UpdateCompanyInputSchema.parse, byName.get('updateCompany-success')!);
    await verify(deleteCompany, copper.DeleteCompanyInputSchema.parse, byName.get('deleteCompany-success')!);
    await verify(updatePerson, copper.UpdatePersonInputSchema.parse, byName.get('updatePerson-success')!);
    await verify(deletePerson, copper.DeletePersonInputSchema.parse, byName.get('deletePerson-success')!);
    await verify(updateTask, copper.UpdateTaskInputSchema.parse, byName.get('updateTask-success')!);
    await verify(deleteTask, copper.DeleteTaskInputSchema.parse, byName.get('deleteTask-success')!);
    await verify(updateProject, copper.UpdateProjectInputSchema.parse, byName.get('updateProject-success')!);
    await verify(deleteProject, copper.DeleteProjectInputSchema.parse, byName.get('deleteProject-success')!);
    await verify(updateOpportunity, copper.UpdateOpportunityInputSchema.parse, byName.get('updateOpportunity-success')!);
    await verify(deleteOpportunity, copper.DeleteOpportunityInputSchema.parse, byName.get('deleteOpportunity-success')!);
    await verify(updateLead, copper.UpdateLeadInputSchema.parse, byName.get('updateLead-success')!);
    await verify(deleteLead, copper.DeleteLeadInputSchema.parse, byName.get('deleteLead-success')!);
    await verify(updateTask, copper.UpdateTaskInputSchema.parse, byName.get('updateTask-serverFailureThenSuccess')!);
    await verify(createCompany, copper.CreateCompanyInputSchema.parse, byName.get('createCompany-success')!);
    await verify(createPerson, copper.CreatePersonInputSchema.parse, byName.get('createPerson-success')!);
    await verify(createTask, copper.CreateTaskInputSchema.parse, byName.get('createTask-success')!);
    await verify(createProject, copper.CreateProjectInputSchema.parse, byName.get('createProject-success')!);
    await verify(createOpportunity, copper.CreateOpportunityInputSchema.parse, byName.get('createOpportunity-success')!);
    await verify(createLead, copper.CreateLeadInputSchema.parse, byName.get('createLead-success')!);
    await verify(createTask, copper.CreateTaskInputSchema.parse, byName.get('createTask-unavailableThenSuccess')!);
    await verify(createTask, copper.CreateTaskInputSchema.parse, byName.get('createTask-reaches-send-cap')!);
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
    if (scenario.expected.uncertain) {
      expect(result.status).toBe('failed');
      expect(result.errorMessage).toContain('uncertain');
      return;
    }
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
