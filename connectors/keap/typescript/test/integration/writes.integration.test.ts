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
import * as keap from '../../src/index.js';
import { ConnectionName } from '../../examples/contact-read/flow.js';
import * as flows from '../../examples/contact-read/writes.js';

it('runs Keap repeat-safe writes through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/keap/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'keap', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { personalAccessToken: new SecretString('sample-keap-personal-access-token') }]]);
  const provider = new keap.KeapClient({ baseUrl: 'http://127.0.0.1:8848' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = keap.newConnection(provider, reference);
  const upsertContact = new flows.UpsertContactFlow(connection);
  const deleteContact = new flows.DeleteContactFlow(connection);
  const updateCompany = new flows.UpdateCompanyFlow(connection);
  const deleteCompany = new flows.DeleteCompanyFlow(connection);
  const updateContactNote = new flows.UpdateContactNoteFlow(connection);
  const deleteContactNote = new flows.DeleteContactNoteFlow(connection);
  const applyContactTag = new flows.ApplyContactTagFlow(connection);
  const removeContactTag = new flows.RemoveContactTagFlow(connection);
  const updateOrderTitle = new flows.UpdateOrderTitleFlow(connection);
  const deleteOrder = new flows.DeleteOrderFlow(connection);
  const updateProduct = new flows.UpdateProductFlow(connection);
  const deleteProduct = new flows.DeleteProductFlow(connection);
  const deleteEmailRecord = new flows.DeleteEmailRecordFlow(connection);
  const deleteFile = new flows.DeleteFileFlow(connection);
  const registry = new Registry([
    upsertContact,
    deleteContact,
    updateCompany,
    deleteCompany,
    updateContactNote,
    deleteContactNote,
    applyContactTag,
    removeContactTag,
    updateOrderTitle,
    deleteOrder,
    updateProduct,
    deleteProduct,
    deleteEmailRecord,
    deleteFile,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-keap-writes-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(upsertContact, keap.UpsertContactInputSchema.parse, byName.get('upsertContact-happy')!);
    await verify(deleteContact, keap.GetContactInputSchema.parse, byName.get('deleteContact-happy')!);
    await verify(updateCompany, keap.UpdateCompanyInputSchema.parse, byName.get('updateCompany-happy')!);
    await verify(deleteCompany, keap.CompanyIDInputSchema.parse, byName.get('deleteCompany-happy')!);
    await verify(updateContactNote, keap.UpdateContactNoteInputSchema.parse, byName.get('updateContactNote-happy')!);
    await verify(deleteContactNote, keap.ContactNoteIDInputSchema.parse, byName.get('deleteContactNote-happy')!);
    await verify(applyContactTag, keap.ContactTagInputSchema.parse, byName.get('applyContactTag-happy')!);
    await verify(removeContactTag, keap.ContactTagInputSchema.parse, byName.get('removeContactTag-happy')!);
    await verify(updateOrderTitle, keap.UpdateOrderTitleInputSchema.parse, byName.get('updateOrderTitle-happy')!);
    await verify(deleteOrder, keap.OrderIDInputSchema.parse, byName.get('deleteOrder-happy')!);
    await verify(updateProduct, keap.UpdateProductInputSchema.parse, byName.get('updateProduct-happy')!);
    await verify(deleteProduct, keap.ProductIDInputSchema.parse, byName.get('deleteProduct-happy')!);
    await verify(deleteEmailRecord, keap.EmailRecordIDInputSchema.parse, byName.get('deleteEmailRecord-happy')!);
    await verify(deleteFile, keap.FileIDInputSchema.parse, byName.get('deleteFile-happy')!);
    await verify(updateCompany, keap.UpdateCompanyInputSchema.parse, byName.get('updateCompany-staleThenConfirmed')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `keap-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
