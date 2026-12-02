// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { it } from 'vitest';
import { RetryError, runMutation, SecretString, StaticCredentialProvider, type Call, type Mutation } from '@superdurable/connectors-sdk';
import { answerRecordedRequest, invokeProductionMutation, loadScenarios, replay, scenarioCall, type ExchangeRecorder, type HeartbeatContext, type Scenario } from '../../../../conformance/runners/typescript/connector_scenarios.js';
import { ProviderTransportError } from '@superdurable/connectors-sdk/providerhttp';
import { VercelClient } from '../src/client.js';
import { CancelDeploymentInputSchema, CreateProjectInputSchema, DeleteDeploymentInputSchema, DeleteProjectInputSchema, GetDeploymentInputSchema, GetProjectInputSchema, ListDeploymentsInputSchema, ListProjectDomainsInputSchema, ListProjectsInputSchema, ProjectDomainInputSchema, UpdateProjectDomainInputSchema, UpdateProjectInputSchema, type CancelDeploymentInput, type CreateProjectInput, type DeleteDeploymentInput, type DeleteProjectInput, type DeletedDeployment, type DeletedProject, type Deployment, type Project, type ProjectDomain, type ProjectDomainInput, type RemovedProjectDomain, type UpdateProjectDomainInput, type UpdateProjectInput } from '../src/generated/models.js';

const scenarios = loadScenarios(new URL('../../../../conformance/connectors/vercel/scenarios.json', import.meta.url), { exactIntegerInputs: true });
const connection = { provider: 'vercel', name: 'vercel' };
it.each(scenarios)('matches Go conformance: $name', scenario => replay(scenario, invokeVercel));

async function invokeVercel(scenario: Scenario, recorder: ExchangeRecorder, context: HeartbeatContext) {
  const client = new VercelClient({ baseUrl: 'http://127.0.0.1:12345' }, new StaticCredentialProvider([[connection, { accessToken: new SecretString(scenario.name === 'listDeployments-defect' ? '' : 'test-accesstoken') }]]), { send: request => answerRecordedRequest(recorder, request, before => new ProviderTransportError(before)) });
  const call = scenarioCall(scenario, connection, 'vercel', context, { reportProgress() {}, writeText() {}, hasProgressStream: () => false, hasTextStream: () => false }) as Call;
  switch (scenario.operation) {
    case 'listDeployments': return client.listDeployments().invoke(call, ListDeploymentsInputSchema.parse(scenario.input));
    case 'getDeployment': return client.getDeployment().invoke(call, GetDeploymentInputSchema.parse(scenario.input));
    case 'cancelDeployment': {
      const input = CancelDeploymentInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.cancelDeployment(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CancelDeploymentInput, Deployment>, call, input), error => error instanceof RetryError);
    }
    case 'deleteDeployment': {
      const input = DeleteDeploymentInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.deleteDeployment(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<DeleteDeploymentInput, DeletedDeployment>, call, input), error => error instanceof RetryError);
    }
    case 'listProjects': return client.listProjects().invoke(call, ListProjectsInputSchema.parse(scenario.input));
    case 'getProject': return client.getProject().invoke(call, GetProjectInputSchema.parse(scenario.input));
    case 'createProject': {
      const input = CreateProjectInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.createProject(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<CreateProjectInput, Project>, call, input), error => error instanceof RetryError);
    }
    case 'updateProject': {
      const input = UpdateProjectInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateProject(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateProjectInput, Project>, call, input), error => error instanceof RetryError);
    }
    case 'deleteProject': {
      const input = DeleteProjectInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.deleteProject(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<DeleteProjectInput, DeletedProject>, call, input), error => error instanceof RetryError);
    }
    case 'listProjectDomains': return client.listProjectDomains().invoke(call, ListProjectDomainsInputSchema.parse(scenario.input));
    case 'getProjectDomain': return client.getProjectDomain().invoke(call, ProjectDomainInputSchema.parse(scenario.input));
    case 'addProjectDomain': {
      const input = ProjectDomainInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.addProjectDomain(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<ProjectDomainInput, ProjectDomain>, call, input), error => error instanceof RetryError);
    }
    case 'updateProjectDomain': {
      const input = UpdateProjectDomainInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.updateProjectDomain(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<UpdateProjectDomainInput, ProjectDomain>, call, input), error => error instanceof RetryError);
    }
    case 'removeProjectDomain': {
      const input = ProjectDomainInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.removeProjectDomain(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<ProjectDomainInput, RemovedProjectDomain>, call, input), error => error instanceof RetryError);
    }
    case 'verifyProjectDomain': {
      const input = ProjectDomainInputSchema.parse(scenario.input);
      return invokeProductionMutation(client.verifyProjectDomain(), scenario.idempotencyKey ?? '',
        recording => runMutation(recording as Mutation<ProjectDomainInput, ProjectDomain>, call, input), error => error instanceof RetryError);
    }
    default: throw new Error(`unknown Vercel operation ${scenario.operation}`);
  }
}
