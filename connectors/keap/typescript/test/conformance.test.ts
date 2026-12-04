// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { KeapClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/keap/scenarios.json', import.meta.url));
const connection = { provider: 'keap', name: 'keap' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeKeap, ''));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeKeap(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { personalAccessToken: SecretString }]> = [[connection, { personalAccessToken: new SecretString('sample-keap-personal-access-token') }]];
  const client = new KeapClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'keap', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'getContact') return client.getContact().invoke(call, models.GetContactInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContacts') return client.listContacts().invoke(call, models.ListContactsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getCompany') return client.getCompany().invoke(call, models.CompanyIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCompanies') return client.listCompanies().invoke(call, models.ListCompaniesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getContactNote') return client.getContactNote().invoke(call, models.ContactNoteIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContactNotes') return client.listContactNotes().invoke(call, models.ListContactNotesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listContactTags') return client.listContactTags().invoke(call, models.ListContactTagsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getOrder') return client.getOrder().invoke(call, models.OrderIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listOrders') return client.listOrders().invoke(call, models.ListOrdersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProduct') return client.getProduct().invoke(call, models.ProductIDInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProducts') return client.listProducts().invoke(call, models.ListProductsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listEmails') return client.listEmails().invoke(call, models.ListEmailsInputSchema.parse(scenario.input));
  if (scenario.operation === 'listFiles') return client.listFiles().invoke(call, models.ListFilesInputSchema.parse(scenario.input));
  if (scenario.operation === 'upsertContact') return productionMutation(client.upsertContact(), call, models.UpsertContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContact') return productionMutation(client.deleteContact(), call, models.GetContactInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateCompany') return productionMutation(client.updateCompany(), call, models.UpdateCompanyInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCompany') return productionMutation(client.deleteCompany(), call, models.CompanyIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateContactNote') return productionMutation(client.updateContactNote(), call, models.UpdateContactNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteContactNote') return productionMutation(client.deleteContactNote(), call, models.ContactNoteIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'applyContactTag') return productionMutation(client.applyContactTag(), call, models.ContactTagInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'removeContactTag') return productionMutation(client.removeContactTag(), call, models.ContactTagInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateOrderTitle') return productionMutation(client.updateOrderTitle(), call, models.UpdateOrderTitleInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteOrder') return productionMutation(client.deleteOrder(), call, models.OrderIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateProduct') return productionMutation(client.updateProduct(), call, models.UpdateProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteProduct') return productionMutation(client.deleteProduct(), call, models.ProductIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteEmailRecord') return productionMutation(client.deleteEmailRecord(), call, models.EmailRecordIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteFile') return productionMutation(client.deleteFile(), call, models.FileIDInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createCompany') return productionMutation(client.createCompany(), call, models.CompanyNameInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createContactNote') return productionMutation(client.createContactNote(), call, models.CreateContactNoteInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createOrder') return productionMutation(client.createOrder(), call, models.CreateOrderInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createProduct') return productionMutation(client.createProduct(), call, models.CreateProductInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createEmailRecord') return productionMutation(client.createEmailRecord(), call, models.CreateEmailRecordInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'sendEmail') return productionMutation(client.sendEmail(), call, models.SendEmailInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Keap operation ${scenario.operation}`);
}
