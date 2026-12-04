// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError, type ProviderRequest } from '@superdurable/connectors-sdk/providerhttp';
import { answerRecordedRequest, ExchangeRecorder, invokeProductionMutation, loadScenarios, replay, scenarioCall, type HeartbeatContext, type Scenario } from '../../../../../conformance/runners/typescript/connector_scenarios.js';
import { ZendeskClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { CreateTicketInputSchema, GetTicketInputSchema, SearchTicketsInputSchema, UpdateTicketInputSchema, type CreateTicketInput, type UpdateTicketInput } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../../conformance/connectors/zendesk/support/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'zendesk', name: 'zendesk-support' };

it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeZendesk, '/api/v2'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeZendesk(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const sender = (request: ProviderRequest) => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before));
  const client = new ZendeskClient({ subdomain: 'acme' }, { resolve: async () => {
    if (scenario.name === 'countOrganizations-missing-credentials') throw new Error('missing fixture credentials');
    return { email: 'agent@acme.example.com', apiToken: new SecretString('zendeskTestToken0123456789abcdef') };
  } },
    { apiBaseURL: 'http://127.0.0.1:12345/api/v2', send: sender, now: () => new Date('2026-01-28T08:45:00Z') });
  const call = scenarioCall(scenario, connection, 'zendesk-support', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'searchTickets') return client.searchTickets().invoke(call, SearchTicketsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getTicket') return client.getTicket().invoke(call, GetTicketInputSchema.parse(scenario.input));
  if (scenario.operation === 'createTicket') return productionMutation(client.createTicket(), call, CreateTicketInputSchema.parse(scenario.input) as CreateTicketInput, scenario.idempotencyKey!);
  if (scenario.operation === 'updateTicket') return productionMutation(client.updateTicket(), call, UpdateTicketInputSchema.parse(scenario.input) as UpdateTicketInput, scenario.idempotencyKey!);
  if (scenario.operation === 'listTickets') return client.listTickets().invoke(call, models.ListTicketsInputSchema.parse(scenario.input));
  if (scenario.operation === 'deleteTicket') return productionMutation(client.deleteTicket(), call, models.DeleteTicketInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'recoverSuspendedTicket') return productionMutation(client.recoverSuspendedTicket(), call, models.RecoverSuspendedTicketInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listTicketFields') return client.listTicketFields().invoke(call, models.ListTicketFieldsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getTicketField') return client.getTicketField().invoke(call, models.GetTicketFieldInputSchema.parse(scenario.input));
  if (scenario.operation === 'listUsers') return client.listUsers().invoke(call, models.ListUsersInputSchema.parse(scenario.input));
  if (scenario.operation === 'getUser') return client.getUser().invoke(call, models.GetUserInputSchema.parse(scenario.input));
  if (scenario.operation === 'searchUsers') return client.searchUsers().invoke(call, models.SearchUsersInputSchema.parse(scenario.input));
  if (scenario.operation === 'createUser') return productionMutation(client.createUser(), call, models.CreateUserInputSchema.parse({ externalId: '', ...scenario.input }), scenario.idempotencyKey!);
  if (scenario.operation === 'updateUser') return productionMutation(client.updateUser(), call, models.UpdateUserInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteUser') return productionMutation(client.deleteUser(), call, models.DeleteUserInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'listOrganizations') return client.listOrganizations().invoke(call, models.ListOrganizationsInputSchema.parse(scenario.input));
  if (scenario.operation === 'countOrganizations') return client.countOrganizations().invoke(call, models.CountOrganizationsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getOrganization') return client.getOrganization().invoke(call, models.GetOrganizationInputSchema.parse(scenario.input));
  if (scenario.operation === 'getOrganizationRelated') return client.getOrganizationRelated().invoke(call, models.GetOrganizationRelatedInputSchema.parse(scenario.input));
  if (scenario.operation === 'listUserOrganizations') return client.listUserOrganizations().invoke(call, models.ListUserOrganizationsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getUserRelated') return client.getUserRelated().invoke(call, models.GetUserRelatedInputSchema.parse(scenario.input));
  if (scenario.operation === 'createOrganization') return productionMutation(client.createOrganization(), call, models.CreateOrganizationInputSchema.parse({ externalId: '', ...scenario.input }), scenario.idempotencyKey!);
  if (scenario.operation === 'updateOrganization') return productionMutation(client.updateOrganization(), call, models.UpdateOrganizationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteOrganization') return productionMutation(client.deleteOrganization(), call, models.DeleteOrganizationInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Zendesk operation ${scenario.operation}`);
}
