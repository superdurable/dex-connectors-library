// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { OracleNetSuiteClient } from '../src/client.js';
import { CreateCustomerInputSchema, CreateVendorInputSchema, GetCustomerInputSchema, GetVendorInputSchema, ListCustomersInputSchema, ListVendorsInputSchema, UpdateCustomerInputSchema, UpdateVendorInputSchema } from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/oracle/netsuite/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'oracle-netsuite', name: 'oracle-netsuite' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeOracleNetSuite, ''));

async function invokeOracleNetSuite(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials = {
    oauthClientId: 'synthetic-client-id', oauthClientSecret: new SecretString('synthetic-client-secret'),
    accessToken: new SecretString('test-oracle-netsuite-token'), refreshToken: new SecretString('synthetic-refresh-token'),
  };
  const client = new OracleNetSuiteClient({
    baseUrl: 'http://127.0.0.1:12345',
    authorizationEndpoint: 'http://127.0.0.1:12345/authorize',
    tokenEndpoint: 'http://127.0.0.1:12345/token',
  }, new StaticCredentialProvider([[connection, credentials]]), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'oracle-netsuite', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listCustomers') return client.listCustomers().invoke(call, ListCustomersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getCustomer') return client.getCustomer().invoke(call, GetCustomerInputSchema.parse(scenario.input));
  if (scenario.operation === 'createCustomer') return productionMutation(client.createCustomer(), call, CreateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCustomer') return productionMutation(client.updateCustomer(), call, UpdateCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCustomer') return productionMutation(client.deleteCustomer(), call, GetCustomerInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listVendors') return client.listVendors().invoke(call, ListVendorsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getVendor') return client.getVendor().invoke(call, GetVendorInputSchema.parse(scenario.input));
  if (scenario.operation === 'createVendor') return productionMutation(client.createVendor(), call, CreateVendorInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateVendor') return productionMutation(client.updateVendor(), call, UpdateVendorInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteVendor') return productionMutation(client.deleteVendor(), call, GetVendorInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown OracleNetSuite operation ${scenario.operation}`);
}

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key, recording => runMutation(recording as Mutation<Input, Output>, call, input),
    error => error instanceof RetryError);
}
