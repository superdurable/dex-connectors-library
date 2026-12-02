// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

export * from './generated/models.js';
export * from './generated/definitions.js';
export * from './generated/steps.js';
export { Connection, newConnection, newConnectionWithOperations } from './generated/connection.js';
export { newProjectConnection } from './project.js';
export { CopperClient, GetLeadOperation, ListLeadStatusesOperation, type CopperClientOptions } from './client.js';
export { GetCompanyOperation, ListCompaniesOperation, GetPersonOperation, ListPeopleOperation, ListCustomerSourcesOperation, ListUsersOperation, ListTasksOperation, GetTaskOperation, ListProjectsOperation, GetProjectOperation, ListOpportunitiesOperation, GetOpportunityOperation, ListLeadsOperation } from './queries.js';
export { UpdateCompanyOperation, DeleteCompanyOperation, UpdatePersonOperation, DeletePersonOperation, UpdateTaskOperation, DeleteTaskOperation, UpdateProjectOperation, DeleteProjectOperation, UpdateOpportunityOperation, DeleteOpportunityOperation, UpdateLeadOperation, DeleteLeadOperation } from './mutations.js';
export { CreateCompanyOperation, CreatePersonOperation, CreateTaskOperation, CreateProjectOperation, CreateOpportunityOperation, CreateLeadOperation } from './limited.js';
