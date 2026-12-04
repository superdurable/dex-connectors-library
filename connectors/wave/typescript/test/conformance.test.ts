// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, type ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { WaveClient } from '../src/client.js';
import * as models from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/wave/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'wave', name: 'wave' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeWave));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeWave(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new WaveClient({ baseUrl: 'http://127.0.0.1:12345' }, {
    resolve: async () => ({ accessToken: new SecretString('sample-wave-access-token') }),
  }, { send: sender });
  const call = scenarioCall(scenario, connection, 'wave', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getCustomer') return client.getCustomer().invoke(call, models.GetCustomerInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCustomers') return client.listCustomers().invoke(call, models.ListCustomersInputSchema.parse(scenario.input));
  if (scenario.operation === 'createCustomer') return productionMutation(client.createCustomer(), call, models.CreateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCustomer') return productionMutation(client.updateCustomer(), call, models.UpdateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCustomer') return productionMutation(client.deleteCustomer(), call, models.DeleteCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listProducts') return client.listProducts().invoke(call, models.ListProductsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProduct') return client.getProduct().invoke(call, models.GetProductInputSchema.parse(scenario.input));
  if (scenario.operation === 'createProduct') return productionMutation(client.createProduct(), call, models.CreateProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateProduct') return productionMutation(client.updateProduct(), call, models.UpdateProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'archiveProduct') return productionMutation(client.archiveProduct(), call, models.ArchiveProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listInvoices') return client.listInvoices().invoke(call, models.ListInvoicesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getInvoice') return client.getInvoice().invoke(call, models.GetInvoiceInputSchema.parse(scenario.input));
  if (scenario.operation === 'createInvoice') return productionMutation(client.createInvoice(), call, models.CreateInvoiceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateInvoice') return productionMutation(client.updateInvoice(), call, models.UpdateInvoiceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'approveInvoice') return productionMutation(client.approveInvoice(), call, models.ApproveInvoiceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteInvoice') return productionMutation(client.deleteInvoice(), call, models.DeleteInvoiceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendInvoice') return productionMutation(client.sendInvoice(), call, models.SendInvoiceInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Wave operation ${scenario.operation}`);
}
