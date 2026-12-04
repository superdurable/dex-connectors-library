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
import * as flows from '../../examples/contact-read/bounded-writes.js';

it('runs Keap bounded writes through a real Dex Worker', async () => {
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
  const createCompany = new flows.CreateCompanyFlow(connection);
  const createContactNote = new flows.CreateContactNoteFlow(connection);
  const createOrder = new flows.CreateOrderFlow(connection);
  const createProduct = new flows.CreateProductFlow(connection);
  const createEmailRecord = new flows.CreateEmailRecordFlow(connection);
  const sendEmail = new flows.SendEmailFlow(connection);
  const registry = new Registry([
    createCompany,
    createContactNote,
    createOrder,
    createProduct,
    createEmailRecord,
    sendEmail,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-keap-bounded-writes-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(createCompany, keap.CompanyNameInputSchema.parse, byName.get('createCompany-happy')!);
    await verify(createContactNote, keap.CreateContactNoteInputSchema.parse, byName.get('createContactNote-happy')!);
    await verify(createOrder, keap.CreateOrderInputSchema.parse, byName.get('createOrder-happy')!);
    await verify(createProduct, keap.CreateProductInputSchema.parse, byName.get('createProduct-happy')!);
    await verify(createEmailRecord, keap.CreateEmailRecordInputSchema.parse, byName.get('createEmailRecord-happy')!);
    await verify(sendEmail, keap.SendEmailInputSchema.parse, byName.get('sendEmail-happy')!);
    await verify(sendEmail, keap.SendEmailInputSchema.parse, byName.get('sendEmail-uncertain')!);
    await verify(createCompany, keap.CompanyNameInputSchema.parse, byName.get('createCompany-unavailableAtCapThenCreated')!);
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
    if (scenario.expected.uncertain) {
      expect(result.status).toBe('failed');
      expect(result.errorMessage).toContain('uncertain');
      return;
    }
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
