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
import * as square from '../../src/index.js';
import { ConnectionName } from '../../examples/resource-read/flow/workflow.js';
import * as flows from '../../examples/resource-read/reads.js';

it('runs Square reads through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/square/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  const reference = { provider: 'square', name: ConnectionName };
  const credentials = new StaticCredentialProvider([[reference, { accessToken: new SecretString('test-token') }]]);
  const provider = new square.Client({ baseUrl: 'http://127.0.0.1:8848' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = square.newConnection(provider, reference);
  const listRefunds = new flows.ListRefundsFlow(connection);
  const getRefund = new flows.GetRefundFlow(connection);
  const listCustomers = new flows.ListCustomersFlow(connection);
  const searchCustomers = new flows.SearchCustomersFlow(connection);
  const getCustomer = new flows.GetCustomerFlow(connection);
  const searchOrders = new flows.SearchOrdersFlow(connection);
  const getOrder = new flows.GetOrderFlow(connection);
  const listCatalogObjects = new flows.ListCatalogObjectsFlow(connection);
  const searchCatalogObjects = new flows.SearchCatalogObjectsFlow(connection);
  const getCatalogObject = new flows.GetCatalogObjectFlow(connection);
  const retrieveInventoryCount = new flows.RetrieveInventoryCountFlow(connection);
  const listInvoices = new flows.ListInvoicesFlow(connection);
  const getInvoice = new flows.GetInvoiceFlow(connection);
  const listLocations = new flows.ListLocationsFlow(connection);
  const getLocation = new flows.GetLocationFlow(connection);
  const registry = new Registry([
    listRefunds,
    getRefund,
    listCustomers,
    searchCustomers,
    getCustomer,
    searchOrders,
    getOrder,
    listCatalogObjects,
    searchCatalogObjects,
    getCatalogObject,
    retrieveInventoryCount,
    listInvoices,
    getInvoice,
    listLocations,
    getLocation,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-square-reads-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(listRefunds, square.ListRefundsInputSchema.parse, byName.get('listRefunds-success')!);
    await verify(getRefund, square.GetRefundInputSchema.parse, byName.get('getRefund-success')!);
    await verify(listCustomers, square.ListCustomersInputSchema.parse, byName.get('listCustomers-success')!);
    await verify(searchCustomers, square.SearchCustomersInputSchema.parse, byName.get('searchCustomers-success')!);
    await verify(getCustomer, square.GetCustomerInputSchema.parse, byName.get('getCustomer-success')!);
    await verify(searchOrders, square.SearchOrdersInputSchema.parse, byName.get('searchOrders-success')!);
    await verify(getOrder, square.GetOrderInputSchema.parse, byName.get('getOrder-success')!);
    await verify(listCatalogObjects, square.ListCatalogObjectsInputSchema.parse, byName.get('listCatalogObjects-success')!);
    await verify(searchCatalogObjects, square.SearchCatalogObjectsInputSchema.parse, byName.get('searchCatalogObjects-success')!);
    await verify(getCatalogObject, square.GetCatalogObjectInputSchema.parse, byName.get('getCatalogObject-success')!);
    await verify(retrieveInventoryCount, square.RetrieveInventoryCountInputSchema.parse, byName.get('retrieveInventoryCount-success')!);
    await verify(listInvoices, square.ListInvoicesInputSchema.parse, byName.get('listInvoices-success')!);
    await verify(getInvoice, square.GetInvoiceInputSchema.parse, byName.get('getInvoice-success')!);
    await verify(listLocations, square.ListLocationsInputSchema.parse, byName.get('listLocations-success')!);
    await verify(getLocation, square.GetLocationInputSchema.parse, byName.get('getLocation-success')!);
    await verify(searchCatalogObjects, square.SearchCatalogObjectsInputSchema.parse,
      byName.get('searchCatalogObjects-unavailableThenListed')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    recorder = new ExchangeRecorder(scenario, '');
    const id = `square-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
