// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { CopperClient } from '../src/client.js';
import * as models from '../src/generated/models.js';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/copper/scenarios.json', import.meta.url));
const connection = { provider: 'copper', name: 'copper' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeCopper, '/developer_api/v1'));

function productionMutation<Input, Output>(operation: Mutation<Input, Output>, call: Call, input: Input, key: string) {
  return invokeProductionMutation(operation, key,
    recording => runMutation(recording as Mutation<Input, Output>, call, input), error => error instanceof RetryError);
}

async function invokeCopper(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const credentials: Array<[typeof connection, { apiKey: SecretString; userEmail: SecretString }]> = scenario.expected.failureKind === 'AUTHENTICATION' ? [] : [[connection, { apiKey: new SecretString('test-token'), userEmail: new SecretString('user@example.com') }]];
  const client = new CopperClient({ baseUrl: 'http://127.0.0.1:12345/developer_api/v1' }, new StaticCredentialProvider(credentials), {
    send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)),
  });
  const call = scenarioCall(scenario, connection, 'copper', context,
    { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  if (scenario.operation === 'listLeadStatuses') return client.listLeadStatuses().invoke(call, models.ListLeadStatusesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getLead') return client.getLead().invoke(call, models.GetLeadInputSchema.parse(scenario.input));
  if (scenario.operation === 'getCompany') return client.getCompany().invoke(call, models.GetCompanyInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCompanies') return client.listCompanies().invoke(call, models.ListCompaniesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getPerson') return client.getPerson().invoke(call, models.GetPersonInputSchema.parse(scenario.input));
  if (scenario.operation === 'listPeople') return client.listPeople().invoke(call, models.ListPeopleInputSchema.parse(scenario.input));
  if (scenario.operation === 'listCustomerSources') return client.listCustomerSources().invoke(call, models.ListCustomerSourcesInputSchema.parse(scenario.input));
  if (scenario.operation === 'listUsers') return client.listUsers().invoke(call, models.ListUsersInputSchema.parse(scenario.input));
  if (scenario.operation === 'listTasks') return client.listTasks().invoke(call, models.ListTasksInputSchema.parse(scenario.input));
  if (scenario.operation === 'getTask') return client.getTask().invoke(call, models.GetTaskInputSchema.parse(scenario.input));
  if (scenario.operation === 'listProjects') return client.listProjects().invoke(call, models.ListProjectsInputSchema.parse(scenario.input));
  if (scenario.operation === 'getProject') return client.getProject().invoke(call, models.GetProjectInputSchema.parse(scenario.input));
  if (scenario.operation === 'listOpportunities') return client.listOpportunities().invoke(call, models.ListOpportunitiesInputSchema.parse(scenario.input));
  if (scenario.operation === 'getOpportunity') return client.getOpportunity().invoke(call, models.GetOpportunityInputSchema.parse(scenario.input));
  if (scenario.operation === 'listLeads') return client.listLeads().invoke(call, models.ListLeadsInputSchema.parse(scenario.input));
  if (scenario.operation === 'updateCompany') return productionMutation(client.updateCompany(), call, models.UpdateCompanyInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteCompany') return productionMutation(client.deleteCompany(), call, models.DeleteCompanyInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updatePerson') return productionMutation(client.updatePerson(), call, models.UpdatePersonInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deletePerson') return productionMutation(client.deletePerson(), call, models.DeletePersonInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateTask') return productionMutation(client.updateTask(), call, models.UpdateTaskInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteTask') return productionMutation(client.deleteTask(), call, models.DeleteTaskInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateProject') return productionMutation(client.updateProject(), call, models.UpdateProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteProject') return productionMutation(client.deleteProject(), call, models.DeleteProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateOpportunity') return productionMutation(client.updateOpportunity(), call, models.UpdateOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteOpportunity') return productionMutation(client.deleteOpportunity(), call, models.DeleteOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'updateLead') return productionMutation(client.updateLead(), call, models.UpdateLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'deleteLead') return productionMutation(client.deleteLead(), call, models.DeleteLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createCompany') return productionMutation(client.createCompany(), call, models.CreateCompanyInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createPerson') return productionMutation(client.createPerson(), call, models.CreatePersonInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createTask') return productionMutation(client.createTask(), call, models.CreateTaskInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createProject') return productionMutation(client.createProject(), call, models.CreateProjectInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createOpportunity') return productionMutation(client.createOpportunity(), call, models.CreateOpportunityInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  if (scenario.operation === 'createLead') return productionMutation(client.createLead(), call, models.CreateLeadInputSchema.parse(scenario.input), scenario.idempotencyKey!);
  throw new Error(`unknown Copper operation ${scenario.operation}`);
}
