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
import * as braintree from '../../src/index.js';
import { ConnectionName } from '../../examples/transaction-read/flow.js';
import * as flows from '../../examples/transaction-read/operations.js';

it('runs Braintree reads through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/braintree/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'braintree', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { publicKey: 'sample-public-key', privateKey: new SecretString('sample-private-key') }]]);
  const provider = new braintree.BraintreeClient({ baseUrl: 'http://127.0.0.1:8848' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = braintree.newConnection(provider, reference);
  const getDispute = new flows.GetDisputeFlow(connection);
  const searchDisputes = new flows.SearchDisputesFlow(connection);
  const searchTransactions = new flows.SearchTransactionsFlow(connection);
  const getCustomer = new flows.GetCustomerFlow(connection);
  const getPaymentMethod = new flows.GetPaymentMethodFlow(connection);
  const getRefund = new flows.GetRefundFlow(connection);
  const registry = new Registry([
    getDispute,
    searchDisputes,
    searchTransactions,
    getCustomer,
    getPaymentMethod,
    getRefund,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-braintree-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(getDispute, braintree.GetDisputeInputSchema.parse, byName.get('getDispute-success')!);
    await verify(searchDisputes, braintree.SearchDisputesInputSchema.parse, byName.get('searchDisputes-success')!);
    await verify(searchTransactions, braintree.SearchTransactionsInputSchema.parse, byName.get('searchTransactions-success')!);
    await verify(getCustomer, braintree.GetCustomerInputSchema.parse, byName.get('getCustomer-found')!);
    await verify(getPaymentMethod, braintree.GetPaymentMethodInputSchema.parse, byName.get('getPaymentMethod-found')!);
    await verify(getRefund, braintree.GetRefundInputSchema.parse, byName.get('getRefund-found')!);

    await verify(getDispute, braintree.GetDisputeInputSchema.parse, byName.get('getDispute-omits-empty-evidence')!);
    await verify(searchTransactions, braintree.SearchTransactionsInputSchema.parse, byName.get('searchTransactions-empty-last-page')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `braintree-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
