// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash, randomUUID } from 'node:crypto';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client, Registry, Worker, openBlobCache, type Flow } from '@superdurable/dex';
import { SecretString, type Call } from '@superdurable/connectors-sdk';
import { expect, it } from 'vitest';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, loadScenarios, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import * as square from '../../src/index.js';
import { ConnectionName } from '../../examples/resource-read/flow/workflow.js';
import * as flows from '../../examples/resource-read/payment-writes.js';
import * as resourceWrites from '../../examples/resource-read/resource-writes.js';

it('runs Square writes through a real Dex Worker', async () => {
  const serverAddress = process.env.DEX_FLOW_SERVICE_ADDRESS;
  if (!serverAddress) throw new Error('set DEX_FLOW_SERVICE_ADDRESS to a running dexcli dev server');
  const fixture = new URL('../../../../../conformance/connectors/square/scenarios.json', import.meta.url);
  const byName = new Map(loadScenarios(fixture).map(scenario => [scenario.name, scenario]));
  let recorder: ExchangeRecorder;
  let testcase: Scenario;
  let flowCallID: string | undefined;
  const reference = { provider: 'square', name: ConnectionName };
  const credentials = { async resolve(call: Call) {
    if (flowCallID === undefined) {
      flowCallID = call.id;
      const recorded = structuredClone(testcase);
      const key = testcase.operation === 'setInventoryPhysicalCount' ? flowCallID
        : 'dex-' + createHash('sha256').update(flowCallID, 'utf8').digest('hex').slice(0, 40);
      for (const exchange of recorded.exchanges) {
        const payload = exchange.requestBody;
        if (payload && typeof payload === 'object' && 'idempotency_key' in payload)
          payload.idempotency_key = key;
      }
      recorder = new ExchangeRecorder(recorded, '');
    } else expect(call.id).toBe(flowCallID);
    return { accessToken: new SecretString('test-token') };
  } };
  const provider = new square.Client({ baseUrl: 'http://127.0.0.1:8848' }, credentials, {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const connection = square.newConnection(provider, reference);
  const createPayment = new flows.CreatePaymentFlow(connection);
  const updatePayment = new flows.UpdatePaymentFlow(connection);
  const cancelPayment = new flows.CancelPaymentFlow(connection);
  const completePayment = new flows.CompletePaymentFlow(connection);
  const refundPayment = new flows.RefundPaymentFlow(connection);
  const createCustomer = new resourceWrites.CreateCustomerFlow(connection);
  const updateCustomer = new resourceWrites.UpdateCustomerFlow(connection);
  const deleteCustomer = new resourceWrites.DeleteCustomerFlow(connection);
  const createOrder = new resourceWrites.CreateOrderFlow(connection);
  const updateOrder = new resourceWrites.UpdateOrderFlow(connection);
  const upsertCatalogObject = new resourceWrites.UpsertCatalogObjectFlow(connection);
  const deleteCatalogObject = new resourceWrites.DeleteCatalogObjectFlow(connection);
  const createInvoice = new resourceWrites.CreateInvoiceFlow(connection);
  const updateInvoice = new resourceWrites.UpdateInvoiceFlow(connection);
  const publishInvoice = new resourceWrites.PublishInvoiceFlow(connection);
  const cancelInvoice = new resourceWrites.CancelInvoiceFlow(connection);
  const deleteInvoice = new resourceWrites.DeleteInvoiceFlow(connection);
  const setInventoryPhysicalCount = new resourceWrites.SetInventoryPhysicalCountFlow(connection);
  const registry = new Registry([
    createPayment,
    updatePayment,
    cancelPayment,
    completePayment,
    refundPayment,
    createCustomer,
    updateCustomer,
    deleteCustomer,
    createOrder,
    updateOrder,
    upsertCatalogObject,
    deleteCatalogObject,
    createInvoice,
    updateInvoice,
    publishInvoice,
    cancelInvoice,
    deleteInvoice,
    setInventoryPhysicalCount,
  ]);
  const directory = await mkdtemp(join(tmpdir(), 'dex-square-writes-'));
  const cache = openBlobCache({ directory, maxBytes: 64 * 1024 * 1024 });
  const worker = new Worker(registry, cache, { serverAddress });
  const client = new Client(registry, cache, { serverAddress });
  try {
    await worker.start();
    await worker.waitPullRegistered({ timeoutMs: 30_000 });
    await verify(createPayment, square.CreatePaymentInputSchema.parse, byName.get('createPayment-success')!);
    await verify(updatePayment, square.UpdatePaymentInputSchema.parse, byName.get('updatePayment-success')!);
    await verify(cancelPayment, square.CancelPaymentInputSchema.parse, byName.get('cancelPayment-success')!);
    await verify(completePayment, square.CompletePaymentInputSchema.parse, byName.get('completePayment-success')!);
    await verify(refundPayment, square.RefundPaymentInputSchema.parse, byName.get('refundPayment-success')!);
    await verify(createPayment, square.CreatePaymentInputSchema.parse, byName.get('createPayment-unavailableThenCreated')!);
    await verify(cancelPayment, square.CancelPaymentInputSchema.parse, byName.get('cancelPayment-lostReplyThenConfirmed')!);
    await verify(completePayment, square.CompletePaymentInputSchema.parse, byName.get('completePayment-lostReplyThenConfirmed')!);
    await verify(createCustomer, square.CreateCustomerInputSchema.parse, byName.get('createCustomer-success')!);
    await verify(updateCustomer, square.UpdateCustomerInputSchema.parse, byName.get('updateCustomer-success')!);
    await verify(deleteCustomer, square.DeleteCustomerInputSchema.parse, byName.get('deleteCustomer-success')!);
    await verify(createOrder, square.CreateOrderInputSchema.parse, byName.get('createOrder-success')!);
    await verify(updateOrder, square.UpdateOrderInputSchema.parse, byName.get('updateOrder-success')!);
    await verify(upsertCatalogObject, square.UpsertCatalogObjectInputSchema.parse, byName.get('upsertCatalogObject-success')!);
    await verify(deleteCatalogObject, square.DeleteCatalogObjectInputSchema.parse, byName.get('deleteCatalogObject-success')!);
    await verify(createInvoice, square.CreateInvoiceInputSchema.parse, byName.get('createInvoice-success')!);
    await verify(updateInvoice, square.UpdateInvoiceInputSchema.parse, byName.get('updateInvoice-success')!);
    await verify(publishInvoice, square.PublishInvoiceInputSchema.parse, byName.get('publishInvoice-success')!);
    await verify(cancelInvoice, square.CancelInvoiceInputSchema.parse, byName.get('cancelInvoice-success')!);
    await verify(deleteInvoice, square.DeleteInvoiceInputSchema.parse, byName.get('deleteInvoice-success')!);
    await verify(setInventoryPhysicalCount, square.SetInventoryPhysicalCountInputSchema.parse, byName.get('setInventoryPhysicalCount-success')!);
    await verify(updateOrder, square.UpdateOrderInputSchema.parse, byName.get('updateOrder-staleThenConfirmed')!);
    await verify(setInventoryPhysicalCount, square.SetInventoryPhysicalCountInputSchema.parse,
      byName.get('setInventoryPhysicalCount-zeroWithFractionalTime')!);
    await verify(deleteCustomer, square.DeleteCustomerInputSchema.parse, byName.get('deleteCustomer-noContent')!);
  } finally {
    await client.close();
    await worker.close();
    cache.close();
    await rm(directory, { recursive: true, force: true });
  }

  async function verify<Input>(flow: Flow<Input>, parse: (value: unknown) => Input, scenario: Scenario): Promise<void> {
    testcase = scenario;
    flowCallID = undefined;
    const id = `square-typescript-${scenario.name}-${randomUUID()}`;
    await client.startFlow(flow, id, parse(scenario.input));
    const result = await client.waitForFlow(id, 30_000);
    recorder.finish();
    expect(result.status, result.errorMessage).toBe('completed');
    expect(result.singleOutput()).toEqual(scenario.expected.output);
  }

}, 120_000);
