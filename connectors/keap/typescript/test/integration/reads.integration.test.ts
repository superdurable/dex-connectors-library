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
import * as flows from '../../examples/contact-read/reads.js';

it('runs Keap reads through a real Dex Worker', async () => {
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
  const listContacts = new flows.ListContactsFlow(connection);
  const getCompany = new flows.GetCompanyFlow(connection);
  const listCompanies = new flows.ListCompaniesFlow(connection);
  const getContactNote = new flows.GetContactNoteFlow(connection);
  const listContactNotes = new flows.ListContactNotesFlow(connection);
  const listContactTags = new flows.ListContactTagsFlow(connection);
  const getOrder = new flows.GetOrderFlow(connection);
  const listOrders = new flows.ListOrdersFlow(connection);
  const getProduct = new flows.GetProductFlow(connection);
  const listProducts = new flows.ListProductsFlow(connection);
  const listEmails = new flows.ListEmailsFlow(connection);
  const listFiles = new flows.ListFilesFlow(connection);
  const registry = new Registry([
    listContacts,
    getCompany,
    listCompanies,
    getContactNote,
    listContactNotes,
    listContactTags,
    getOrder,
    listOrders,
    getProduct,
    listProducts,
    listEmails,
    listFiles,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-keap-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(listContacts, keap.ListContactsInputSchema.parse, byName.get('listContacts-happy')!);
    await verify(getCompany, keap.CompanyIDInputSchema.parse, byName.get('getCompany-found')!);
    await verify(listCompanies, keap.ListCompaniesInputSchema.parse, byName.get('listCompanies-defaultSizeAndOpaqueToken')!);
    await verify(getContactNote, keap.ContactNoteIDInputSchema.parse, byName.get('getContactNote-happy')!);
    await verify(listContactNotes, keap.ListContactNotesInputSchema.parse, byName.get('listContactNotes-happy')!);
    await verify(listContactTags, keap.ListContactTagsInputSchema.parse, byName.get('listContactTags-happy')!);
    await verify(getOrder, keap.OrderIDInputSchema.parse, byName.get('getOrder-happy')!);
    await verify(listOrders, keap.ListOrdersInputSchema.parse, byName.get('listOrders-happy')!);
    await verify(getProduct, keap.ProductIDInputSchema.parse, byName.get('getProduct-happy')!);
    await verify(listProducts, keap.ListProductsInputSchema.parse, byName.get('listProducts-happy')!);
    await verify(listEmails, keap.ListEmailsInputSchema.parse, byName.get('listEmails-happy')!);
    await verify(listFiles, keap.ListFilesInputSchema.parse, byName.get('listFiles-happy')!);
    await verify(listContacts, keap.ListContactsInputSchema.parse, byName.get('listContacts-unavailableThenListed')!);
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
