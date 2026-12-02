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
import * as creatio from '../../src/index.js';
import { ConnectionName } from '../../examples/contact-inspection/flow.js';
import * as flows from '../../examples/contact-inspection/operations.js';

it('runs Creatio operations through Dex and limits creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/creatio/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'creatio', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { clientId: 'sample-client-id', clientSecret: new SecretString('sample-client-secret'), accessToken: new SecretString('sample-access-token') }]]);
  const provider = new creatio.CreatioClient({ baseUrl: 'http://127.0.0.1:8848', tokenEndpoint: 'http://127.0.0.1:8848/connect/token' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = creatio.newConnection(provider, reference);
  const getLead = new flows.GetLeadFlow(connection);
  const listLeads = new flows.ListLeadsFlow(connection);
  const createLead = new flows.CreateLeadFlow(connection);
  const updateLead = new flows.UpdateLeadFlow(connection);
  const deleteLead = new flows.DeleteLeadFlow(connection);
  const getAccount = new flows.GetAccountFlow(connection);
  const listAccounts = new flows.ListAccountsFlow(connection);
  const createAccount = new flows.CreateAccountFlow(connection);
  const updateAccount = new flows.UpdateAccountFlow(connection);
  const deleteAccount = new flows.DeleteAccountFlow(connection);
  const getOpportunity = new flows.GetOpportunityFlow(connection);
  const listOpportunities = new flows.ListOpportunitiesFlow(connection);
  const createOpportunity = new flows.CreateOpportunityFlow(connection);
  const updateOpportunity = new flows.UpdateOpportunityFlow(connection);
  const deleteOpportunity = new flows.DeleteOpportunityFlow(connection);
  const getActivity = new flows.GetActivityFlow(connection);
  const listActivities = new flows.ListActivitiesFlow(connection);
  const createActivity = new flows.CreateActivityFlow(connection);
  const updateActivity = new flows.UpdateActivityFlow(connection);
  const deleteActivity = new flows.DeleteActivityFlow(connection);
  const listContacts = new flows.ListContactsFlow(connection);
  const createContact = new flows.CreateContactFlow(connection);
  const updateContact = new flows.UpdateContactFlow(connection);
  const deleteContact = new flows.DeleteContactFlow(connection);
  const registry = new Registry([
    getLead,
    listLeads,
    createLead,
    updateLead,
    deleteLead,
    getAccount,
    listAccounts,
    createAccount,
    updateAccount,
    deleteAccount,
    getOpportunity,
    listOpportunities,
    createOpportunity,
    updateOpportunity,
    deleteOpportunity,
    getActivity,
    listActivities,
    createActivity,
    updateActivity,
    deleteActivity,
    listContacts,
    createContact,
    updateContact,
    deleteContact,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-creatio-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, getLead, creatio.GetLeadInputSchema.parse, byName.get('getLead-found')!);
    await verify(client, listLeads, creatio.ListLeadsInputSchema.parse, byName.get('listLeads-success')!);
    await verify(client, createLead, creatio.CreateLeadInputSchema.parse, byName.get('createLead-success')!);
    await verify(client, updateLead, creatio.UpdateLeadInputSchema.parse, byName.get('updateLead-success')!);
    await verify(client, deleteLead, creatio.DeleteLeadInputSchema.parse, byName.get('deleteLead-success')!);
    await verify(client, getAccount, creatio.GetAccountInputSchema.parse, byName.get('getAccount-found')!);
    await verify(client, listAccounts, creatio.ListAccountsInputSchema.parse, byName.get('listAccounts-success')!);
    await verify(client, createAccount, creatio.CreateAccountInputSchema.parse, byName.get('createAccount-success')!);
    await verify(client, updateAccount, creatio.UpdateAccountInputSchema.parse, byName.get('updateAccount-success')!);
    await verify(client, deleteAccount, creatio.DeleteAccountInputSchema.parse, byName.get('deleteAccount-success')!);
    await verify(client, getOpportunity, creatio.GetOpportunityInputSchema.parse, byName.get('getOpportunity-found')!);
    await verify(client, listOpportunities, creatio.ListOpportunitiesInputSchema.parse, byName.get('listOpportunities-success')!);
    await verify(client, createOpportunity, creatio.CreateOpportunityInputSchema.parse, byName.get('createOpportunity-success')!);
    await verify(client, updateOpportunity, creatio.UpdateOpportunityInputSchema.parse, byName.get('updateOpportunity-success')!);
    await verify(client, deleteOpportunity, creatio.DeleteOpportunityInputSchema.parse, byName.get('deleteOpportunity-success')!);
    await verify(client, getActivity, creatio.GetActivityInputSchema.parse, byName.get('getActivity-found')!);
    await verify(client, listActivities, creatio.ListActivitiesInputSchema.parse, byName.get('listActivities-success')!);
    await verify(client, createActivity, creatio.CreateActivityInputSchema.parse, byName.get('createActivity-success')!);
    await verify(client, updateActivity, creatio.UpdateActivityInputSchema.parse, byName.get('updateActivity-success')!);
    await verify(client, deleteActivity, creatio.DeleteActivityInputSchema.parse, byName.get('deleteActivity-success')!);
    await verify(client, listContacts, creatio.ListContactsInputSchema.parse, byName.get('listContacts-success')!);
    await verify(client, createContact, creatio.CreateContactInputSchema.parse, byName.get('createContact-success')!);
    await verify(client, updateContact, creatio.UpdateContactInputSchema.parse, byName.get('updateContact-success')!);
    await verify(client, deleteContact, creatio.DeleteContactInputSchema.parse, byName.get('deleteContact-success')!);
    await verify(client, createActivity, creatio.CreateActivityInputSchema.parse, byName.get('createActivity-nanosecond-range')!);
    await verify(client, updateContact, creatio.UpdateContactInputSchema.parse, byName.get('updateContact-clear-email')!);

    const created = byName.get('createContact-success')!;
    const unavailable = byName.get('createContact-serverUnavailable')!.exchanges[0]!;
    await verify(client, createContact, creatio.CreateContactInputSchema.parse, {
      ...created, name: 'createContact-retried', exchanges: [unavailable, ...created.exchanges],
      expected: { ...created.expected, requestCount: 2 },
    });
    await verifyUncertain(client, createContact, creatio.CreateContactInputSchema.parse,
      byName.get('createContact-send-cap-from-first-attempt')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `creatio-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `creatio-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
