// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, SecretString, runMutation, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { Client } from '../src/client.js';
import * as models from '../src/generated/models.js';

const supportedOperations = new Set(['getPayment', 'listPayments',
  'createPayment',
  'updatePayment',
  'cancelPayment',
  'completePayment',
  'refundPayment',
  'listRefunds',
  'getRefund',
  'listCustomers',
  'searchCustomers',
  'getCustomer',
  'searchOrders',
  'getOrder',
  'listCatalogObjects',
  'searchCatalogObjects',
  'getCatalogObject',
  'retrieveInventoryCount',
  'listInvoices',
  'getInvoice',
  'listLocations',
  'getLocation',
]);
const missingCredentialCases = new Set([
  'listPayments-defect',
  'listRefunds-defect',
  'listCustomers-defect',
  'listCatalogObjects-defect',
  'listLocations-defect',
]);
const scenarios = loadScenarios(new URL('../../../../conformance/connectors/square/scenarios.json', import.meta.url))
  .filter(scenario => supportedOperations.has(scenario.operation));
const connection = { provider: 'square', name: 'square' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeSquare));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeSquare(scenario: Scenario, recorder: ExchangeRecorder) {
  const send = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new Client({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ accessToken: new SecretString(missingCredentialCases.has(scenario.name) ? '' : 'test-token') }),
  }, { send });
  const call = scenarioCall(scenario, connection, 'square', {
    flowId: 'square-conformance', cancellationSignal: new AbortController().signal,
  }, { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listPayments') return client.listPayments().invoke(call, models.ListPaymentsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getPayment') return client.getPayment().invoke(call, models.GetPaymentInputSchema.parse(scenario.input));
  if (scenario.operation === 'listRefunds') return client.listRefunds().invoke(call, models.ListRefundsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getRefund') return client.getRefund().invoke(call, models.GetRefundInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCustomers') return client.listCustomers().invoke(call, models.ListCustomersInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchCustomers') return client.searchCustomers().invoke(call, models.SearchCustomersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getCustomer') return client.getCustomer().invoke(call, models.GetCustomerInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchOrders') return client.searchOrders().invoke(call, models.SearchOrdersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getOrder') return client.getOrder().invoke(call, models.GetOrderInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCatalogObjects') return client.listCatalogObjects().invoke(call, models.ListCatalogObjectsInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchCatalogObjects') return client.searchCatalogObjects().invoke(call, models.SearchCatalogObjectsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getCatalogObject') return client.getCatalogObject().invoke(call, models.GetCatalogObjectInputSchema.parse(scenario.input));
  if (scenario.operation === 'retrieveInventoryCount') return client.retrieveInventoryCount().invoke(call, models.RetrieveInventoryCountInputSchema.parse(scenario.input));
  if (scenario.operation === 'listInvoices') return client.listInvoices().invoke(call, models.ListInvoicesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInvoice') return client.getInvoice().invoke(call, models.GetInvoiceInputSchema.parse(scenario.input));
  if (scenario.operation === 'listLocations') return client.listLocations().invoke(call, models.ListLocationsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getLocation') return client.getLocation().invoke(call, models.GetLocationInputSchema.parse(scenario.input));
  if (scenario.operation === 'createPayment') return productionMutation(client.createPayment(), call, models.CreatePaymentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updatePayment') return productionMutation(client.updatePayment(), call, models.UpdatePaymentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'cancelPayment') return productionMutation(client.cancelPayment(), call, models.CancelPaymentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'completePayment') return productionMutation(client.completePayment(), call, models.CompletePaymentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'refundPayment') return productionMutation(client.refundPayment(), call, models.RefundPaymentInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Square operation ${scenario.operation}`);
}
