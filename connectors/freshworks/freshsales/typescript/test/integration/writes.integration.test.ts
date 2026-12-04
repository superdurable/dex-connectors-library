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
import * as flows from '../../examples/contact-view-discovery/writes.js';

it('runs Freshsales repeat-safe writes through a real Dex Worker', async () => {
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
  const updateContact = new flows.UpdateContactFlow(connection);
  const deleteContact = new flows.DeleteContactFlow(connection);
  const updateAccount = new flows.UpdateAccountFlow(connection);
  const deleteAccount = new flows.DeleteAccountFlow(connection);
  const updateDeal = new flows.UpdateDealFlow(connection);
  const deleteDeal = new flows.DeleteDealFlow(connection);
  const updateNote = new flows.UpdateNoteFlow(connection);
  const deleteNote = new flows.DeleteNoteFlow(connection);
  const updateAppointment = new flows.UpdateAppointmentFlow(connection);
  const deleteAppointment = new flows.DeleteAppointmentFlow(connection);
  const updateSalesActivity = new flows.UpdateSalesActivityFlow(connection);
  const deleteSalesActivity = new flows.DeleteSalesActivityFlow(connection);
  const registry = new Registry([
    updateContact,
    deleteContact,
    updateAccount,
    deleteAccount,
    updateDeal,
    deleteDeal,
    updateNote,
    deleteNote,
    updateAppointment,
    deleteAppointment,
    updateSalesActivity,
    deleteSalesActivity,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-freshsales-writes-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(updateContact, freshsales.UpdateContactInputSchema.parse, byName.get('updateContact-success')!);
    await verify(deleteContact, freshsales.DeleteContactInputSchema.parse, byName.get('deleteContact-success')!);
    await verify(updateAccount, freshsales.UpdateAccountInputSchema.parse, byName.get('updateAccount-success')!);
    await verify(deleteAccount, freshsales.DeleteAccountInputSchema.parse, byName.get('deleteAccount-success')!);
    await verify(updateDeal, freshsales.UpdateDealInputSchema.parse, byName.get('updateDeal-success')!);
    await verify(deleteDeal, freshsales.DeleteDealInputSchema.parse, byName.get('deleteDeal-success')!);
    await verify(updateNote, freshsales.UpdateNoteInputSchema.parse, byName.get('updateNote-success')!);
    await verify(deleteNote, freshsales.DeleteNoteInputSchema.parse, byName.get('deleteNote-success')!);
    await verify(updateAppointment, freshsales.UpdateAppointmentInputSchema.parse, byName.get('updateAppointment-success')!);
    await verify(deleteAppointment, freshsales.DeleteAppointmentInputSchema.parse, byName.get('deleteAppointment-success')!);
    await verify(updateSalesActivity, freshsales.UpdateSalesActivityInputSchema.parse, byName.get('updateSalesActivity-success')!);
    await verify(deleteSalesActivity, freshsales.DeleteSalesActivityInputSchema.parse, byName.get('deleteSalesActivity-success')!);
    await verify(updateAccount, freshsales.UpdateAccountInputSchema.parse, byName.get('updateAccount-stale-read-then-confirmed')!);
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
