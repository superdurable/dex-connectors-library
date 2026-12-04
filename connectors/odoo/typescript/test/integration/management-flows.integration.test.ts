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
import * as odoo from '../../src/index.js';
import { ConnectionName } from '../../examples/partner-search/flow.js';
import * as flows from '../../examples/partner-search/operations.js';

it('runs Odoo operations through Dex and limits creation dispatches', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/odoo/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture, { exactIntegerInputs: true }).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'odoo', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, {
    apiKey: new SecretString('sample-odoo-api-key'),
  }]]);
  const provider = new odoo.OdooClient({
    baseUrl: 'http://127.0.0.1:8848', database: 'mycompany',
  }, credentials, { send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)) });
  const connection = odoo.newConnection(provider, reference);
  const listContacts = new flows.ListContactsFlow(connection);
  const getContact = new flows.GetContactFlow(connection);
  const createContact = new flows.CreateContactFlow(connection);
  const updateContact = new flows.UpdateContactFlow(connection);
  const deleteContact = new flows.DeleteContactFlow(connection);
  const listOpportunities = new flows.ListOpportunitiesFlow(connection);
  const getOpportunity = new flows.GetOpportunityFlow(connection);
  const createOpportunity = new flows.CreateOpportunityFlow(connection);
  const updateOpportunity = new flows.UpdateOpportunityFlow(connection);
  const deleteOpportunity = new flows.DeleteOpportunityFlow(connection);
  const listRecords = new flows.ListRecordsFlow(connection);
  const getRecord = new flows.GetRecordFlow(connection);
  const createRecord = new flows.CreateRecordFlow(connection);
  const updateRecord = new flows.UpdateRecordFlow(connection);
  const deleteRecord = new flows.DeleteRecordFlow(connection);
  const registry = new Registry([
    listContacts,
    getContact,
    createContact,
    updateContact,
    deleteContact,
    listOpportunities,
    getOpportunity,
    createOpportunity,
    updateOpportunity,
    deleteOpportunity,
    listRecords,
    getRecord,
    createRecord,
    updateRecord,
    deleteRecord,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-odoo-management-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(client, listContacts, odoo.ListContactsInputSchema.parse, byName.get('listContacts-success')!);
    await verify(client, getContact, odoo.GetContactInputSchema.parse, byName.get('getContact-success')!);
    await verify(client, createContact, odoo.CreateContactInputSchema.parse, byName.get('createContact-success')!);
    await verify(client, updateContact, odoo.UpdateContactInputSchema.parse, byName.get('updateContact-success')!);
    await verify(client, deleteContact, odoo.DeleteContactInputSchema.parse, byName.get('deleteContact-success')!);
    await verify(client, listOpportunities, odoo.ListOpportunitiesInputSchema.parse, byName.get('listOpportunities-success')!);
    await verify(client, getOpportunity, odoo.GetOpportunityInputSchema.parse, byName.get('getOpportunity-success')!);
    await verify(client, createOpportunity, odoo.CreateOpportunityInputSchema.parse, byName.get('createOpportunity-success')!);
    await verify(client, updateOpportunity, odoo.UpdateOpportunityInputSchema.parse, byName.get('updateOpportunity-success')!);
    await verify(client, deleteOpportunity, odoo.DeleteOpportunityInputSchema.parse, byName.get('deleteOpportunity-success')!);
    await verify(client, listRecords, odoo.ListRecordsInputSchema.parse, byName.get('listRecords-success')!);
    await verify(client, getRecord, odoo.GetRecordInputSchema.parse, byName.get('getRecord-success')!);
    await verify(client, createRecord, odoo.CreateRecordInputSchema.parse, byName.get('createRecord-success')!);
    await verify(client, updateRecord, odoo.UpdateRecordInputSchema.parse, byName.get('updateRecord-success')!);
    await verify(client, deleteRecord, odoo.DeleteRecordInputSchema.parse, byName.get('deleteRecord-success')!);

    const created = byName.get('createRecord-success')!;
    const retry = byName.get('createRecord-unavailable')!.exchanges[0]!;
    await verify(client, createRecord, odoo.CreateRecordInputSchema.parse, {
      ...created, exchanges: [retry, ...created.exchanges], expected: { ...created.expected, requestCount: 2 },
    });

    await verify(client, getRecord, odoo.GetRecordInputSchema.parse, byName.get('getRecord-nested-json-int64')!);
    await verify(client, createRecord, odoo.CreateRecordInputSchema.parse, byName.get('createRecord-nested-json-int64')!);

    const duplicate = byName.get('createContact-rejected')!;
    const failure = byName.get('createContact-unknown-409')!.exchanges[0]!;
    await verifyUncertain(client, createContact, odoo.CreateContactInputSchema.parse, {
      ...duplicate, exchanges: [failure, ...duplicate.exchanges, ...duplicate.exchanges],
      expected: { ...duplicate.expected, requestCount: 3 },
    });
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `odoo-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    const expected = scenario.recordedOutputJSON
      ? odoo.parseExactIntegerJSON(scenario.recordedOutputJSON) : scenario.expected.output;
    expect(result.singleOutput(odoo.exactIntegerJSONCodec<unknown>())).toEqual(expected);
  }

  async function verifyUncertain<Input>(client: Client, flow: Flow<Input>, parse: (value: unknown) => Input,
    scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `odoo-uncertain-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status).toBe('failed');
    expect(result.errorMessage).toMatch(/uncertain/i);
  }
}, 120_000);
