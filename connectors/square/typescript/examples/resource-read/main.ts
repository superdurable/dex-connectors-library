// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { loadFromEnvironment } from '@superdurable/connectors-sdk/projectconfig';
import { newProjectConnection } from '@superdurable/connector-square';
import { ConnectionName, ResourceReadFlow } from './flow/workflow.js';
import * as paymentWrites from './payment-writes.js';
import * as reads from './reads.js';
import * as resourceWrites from './resource-writes.js';
import { runResourceReadWorker } from './worker-runtime.js';

const stop = new AbortController();
const handleSignal = (): void => { stop.abort(); };
process.once('SIGINT', handleSignal);
process.once('SIGTERM', handleSignal);

try {
  const project = await loadFromEnvironment();
  const connection = newProjectConnection(project, ConnectionName);
  await runResourceReadWorker(new ResourceReadFlow(connection), stop.signal, [
    new reads.ListRefundsFlow(connection),
    new reads.GetRefundFlow(connection),
    new reads.ListCustomersFlow(connection),
    new reads.SearchCustomersFlow(connection),
    new reads.GetCustomerFlow(connection),
    new reads.SearchOrdersFlow(connection),
    new reads.GetOrderFlow(connection),
    new reads.ListCatalogObjectsFlow(connection),
    new reads.SearchCatalogObjectsFlow(connection),
    new reads.GetCatalogObjectFlow(connection),
    new reads.RetrieveInventoryCountFlow(connection),
    new reads.ListInvoicesFlow(connection),
    new reads.GetInvoiceFlow(connection),
    new reads.ListLocationsFlow(connection),
    new reads.GetLocationFlow(connection),
    new paymentWrites.CreatePaymentFlow(connection),
    new paymentWrites.UpdatePaymentFlow(connection),
    new paymentWrites.CancelPaymentFlow(connection),
    new paymentWrites.CompletePaymentFlow(connection),
    new paymentWrites.RefundPaymentFlow(connection),
    new resourceWrites.CreateCustomerFlow(connection),
    new resourceWrites.UpdateCustomerFlow(connection),
    new resourceWrites.DeleteCustomerFlow(connection),
    new resourceWrites.CreateOrderFlow(connection),
    new resourceWrites.UpdateOrderFlow(connection),
    new resourceWrites.UpsertCatalogObjectFlow(connection),
    new resourceWrites.DeleteCatalogObjectFlow(connection),
    new resourceWrites.CreateInvoiceFlow(connection),
    new resourceWrites.UpdateInvoiceFlow(connection),
    new resourceWrites.PublishInvoiceFlow(connection),
    new resourceWrites.CancelInvoiceFlow(connection),
    new resourceWrites.DeleteInvoiceFlow(connection),
    new resourceWrites.SetInventoryPhysicalCountFlow(connection),
  ]);
} catch {
  console.error('Square read Worker could not start or stopped with an error.');
  process.exitCode = 1;
} finally {
  process.off('SIGINT', handleSignal);
  process.off('SIGTERM', handleSignal);
}
