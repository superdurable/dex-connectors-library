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
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as freshsales from '../../src/index.js';
import { ConnectionName } from '../../examples/contact-view-discovery/flow.js';
import * as flows from '../../examples/contact-view-discovery/reads.js';

it('runs Freshsales reads through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../../conformance/connectors/freshworks/freshsales/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'freshsales', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('test-token') }]]);
  const provider = new freshsales.FreshsalesClient({ baseUrl: 'http://127.0.0.1:8848/crm/sales/api' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = freshsales.newConnection(provider, reference);
  const listContacts = new flows.ListContactsFlow(connection);
  const listAccountViews = new flows.ListAccountViewsFlow(connection);
  const getAccount = new flows.GetAccountFlow(connection);
  const listAccounts = new flows.ListAccountsFlow(connection);
  const listDealViews = new flows.ListDealViewsFlow(connection);
  const getDeal = new flows.GetDealFlow(connection);
  const listDeals = new flows.ListDealsFlow(connection);
  const getAppointment = new flows.GetAppointmentFlow(connection);
  const listAppointments = new flows.ListAppointmentsFlow(connection);
  const getSalesActivity = new flows.GetSalesActivityFlow(connection);
  const listSalesActivities = new flows.ListSalesActivitiesFlow(connection);
  const registry = new Registry([
    listContacts,
    listAccountViews,
    getAccount,
    listAccounts,
    listDealViews,
    getDeal,
    listDeals,
    getAppointment,
    listAppointments,
    getSalesActivity,
    listSalesActivities,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-freshsales-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(listContacts, freshsales.ListContactsInputSchema.parse, byName.get('listContacts-success')!);
    await verify(listAccountViews, freshsales.ListAccountViewsInputSchema.parse, byName.get('listAccountViews-success')!);
    await verify(getAccount, freshsales.GetAccountInputSchema.parse, byName.get('getAccount-success')!);
    await verify(listAccounts, freshsales.ListAccountsInputSchema.parse, byName.get('listAccounts-success')!);
    await verify(listDealViews, freshsales.ListDealViewsInputSchema.parse, byName.get('listDealViews-success')!);
    await verify(getDeal, freshsales.GetDealInputSchema.parse, byName.get('getDeal-success')!);
    await verify(listDeals, freshsales.ListDealsInputSchema.parse, byName.get('listDeals-success')!);
    await verify(getAppointment, freshsales.GetAppointmentInputSchema.parse, byName.get('getAppointment-success')!);
    await verify(listAppointments, freshsales.ListAppointmentsInputSchema.parse, byName.get('listAppointments-success')!);
    await verify(getSalesActivity, freshsales.GetSalesActivityInputSchema.parse, byName.get('getSalesActivity-success')!);
    await verify(listSalesActivities, freshsales.ListSalesActivitiesInputSchema.parse, byName.get('listSalesActivities-success')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/crm/sales/api');
    const id = `freshsales-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
