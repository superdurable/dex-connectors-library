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
import * as flows from '../../examples/contact-view-discovery/creates.js';

it('runs Freshsales creates through a real Dex Worker', async () => {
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
  const createContact = new flows.CreateContactFlow(connection);
  const createAccount = new flows.CreateAccountFlow(connection);
  const createDeal = new flows.CreateDealFlow(connection);
  const createNote = new flows.CreateNoteFlow(connection);
  const createAppointment = new flows.CreateAppointmentFlow(connection);
  const createSalesActivity = new flows.CreateSalesActivityFlow(connection);
  const registry = new Registry([
    createContact,
    createAccount,
    createDeal,
    createNote,
    createAppointment,
    createSalesActivity,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-freshsales-creates-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(createContact, freshsales.CreateContactInputSchema.parse, byName.get('createContact-success')!);
    await verify(createAccount, freshsales.CreateAccountInputSchema.parse, byName.get('createAccount-success')!);
    await verify(createDeal, freshsales.CreateDealInputSchema.parse, byName.get('createDeal-success')!);
    await verify(createNote, freshsales.CreateNoteInputSchema.parse, byName.get('createNote-success')!);
    await verify(createAppointment, freshsales.CreateAppointmentInputSchema.parse, byName.get('createAppointment-success')!);
    await verify(createSalesActivity, freshsales.CreateSalesActivityInputSchema.parse, byName.get('createSalesActivity-success')!);
    await verify(createAccount, freshsales.CreateAccountInputSchema.parse, byName.get('createAccount-unavailableThenSuccess')!);
    await verify(createContact, freshsales.CreateContactInputSchema.parse, byName.get('createContact-sendCap')!);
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
    if (scenario.expected.uncertain) {
      expect(result.status).toBe('failed');
      expect(result.errorMessage).toContain('uncertain');
      return;
    }
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
