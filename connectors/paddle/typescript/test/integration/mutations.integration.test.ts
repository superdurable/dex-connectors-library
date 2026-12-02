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
import * as paddle from '../../src/index.js';
import { ConnectionName } from '../../examples/transaction-inspection/flow.js';
import * as flows from '../../examples/transaction-inspection/safe-flows.js';

it('runs Paddle repeat-safe writes through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/paddle/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'paddle', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { apiKey: new SecretString('sample-paddle-api-key') }]]);
  const provider = new paddle.PaddleClient({ baseUrl: 'http://127.0.0.1:8848/api' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = paddle.newConnection(provider, reference);
  const updateCustomer = new flows.UpdateCustomerFlow(connection);
  const archiveCustomer = new flows.ArchiveCustomerFlow(connection);
  const updateDiscount = new flows.UpdateDiscountFlow(connection);
  const archiveDiscount = new flows.ArchiveDiscountFlow(connection);
  const updateProduct = new flows.UpdateProductFlow(connection);
  const archiveProduct = new flows.ArchiveProductFlow(connection);
  const updatePrice = new flows.UpdatePriceFlow(connection);
  const archivePrice = new flows.ArchivePriceFlow(connection);
  const updateTransaction = new flows.UpdateTransactionFlow(connection);
  const cancelTransaction = new flows.CancelTransactionFlow(connection);
  const setNextBillingDate = new flows.SetNextBillingDateFlow(connection);
  const registry = new Registry([
    updateCustomer,
    archiveCustomer,
    updateDiscount,
    archiveDiscount,
    updateProduct,
    archiveProduct,
    updatePrice,
    archivePrice,
    updateTransaction,
    cancelTransaction,
    setNextBillingDate,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-paddle-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(updateCustomer, paddle.UpdateCustomerInputSchema.parse, byName.get('updateCustomer-updated')!);
    await verify(archiveCustomer, paddle.CustomerIDInputSchema.parse, byName.get('archiveCustomer-archived')!);
    await verify(updateDiscount, paddle.UpdateDiscountInputSchema.parse, byName.get('updateDiscount-updated')!);
    await verify(archiveDiscount, paddle.DiscountIDInputSchema.parse, byName.get('archiveDiscount-archived')!);
    await verify(updateProduct, paddle.UpdateProductInputSchema.parse, byName.get('updateProduct-updated')!);
    await verify(archiveProduct, paddle.ProductIDInputSchema.parse, byName.get('archiveProduct-archived')!);
    await verify(updatePrice, paddle.UpdatePriceInputSchema.parse, byName.get('updatePrice-updated')!);
    await verify(archivePrice, paddle.PriceIDInputSchema.parse, byName.get('archivePrice-archived')!);
    await verify(updateTransaction, paddle.UpdateTransactionInputSchema.parse, byName.get('updateTransaction-updated')!);
    await verify(cancelTransaction, paddle.GetTransactionInputSchema.parse, byName.get('cancelTransaction-canceled')!);
    await verify(setNextBillingDate, paddle.SetNextBillingDateInputSchema.parse, byName.get('setNextBillingDate-invalid-response')!);
    await verify(setNextBillingDate, paddle.SetNextBillingDateInputSchema.parse, byName.get('setNextBillingDate-serverFailureThenSuccess')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '/api');
    const id = `paddle-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
