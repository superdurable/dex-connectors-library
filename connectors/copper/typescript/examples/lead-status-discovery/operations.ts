// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CompaniesPage,
  type CompanyMetadata,
  type CustomerSourcesList,
  type GetCompanyInput,
  type GetOpportunityInput,
  type GetPersonInput,
  type GetProjectInput,
  type GetTaskInput,
  type LeadsPage,
  type ListCompaniesInput,
  type ListCustomerSourcesInput,
  type ListLeadsInput,
  type ListOpportunitiesInput,
  type ListPeopleInput,
  type ListProjectsInput,
  type ListTasksInput,
  type ListUsersInput,
  type OpportunitiesPage,
  type OpportunityMetadata,
  type PeoplePage,
  type PersonMetadata,
  type ProjectMetadata,
  type ProjectsPage,
  type TaskMetadata,
  type TasksPage,
  type UsersPage,
  newGetCompanyStep,
  newListCompaniesStep,
  newGetPersonStep,
  newListPeopleStep,
  newListCustomerSourcesStep,
  newListUsersStep,
  newListTasksStep,
  newGetTaskStep,
  newListProjectsStep,
  newGetProjectStep,
  newListOpportunitiesStep,
  newGetOpportunityStep,
  newListLeadsStep,
} from '@superdurable/connector-copper';

const ConnectionName = 'copper';


/** Read Copper company. */
export class GetCompanyFlow implements Flow<GetCompanyInput> {
  private readonly completed = new GetCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperGetCompanyTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<GetCompanyInput> {
    const operation = newGetCompanyStep<GetCompanyInput>({
      stepType: 'CopperGetCompany',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Read Copper company." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class GetCompanyCompleted implements Step<QueryResult<CompanyMetadata>> {
  getStepType(): string { return 'CopperGetCompanyCompleted'; }
  execute(context: Context, result: QueryResult<CompanyMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Copper companies. */
export class ListCompaniesFlow implements Flow<ListCompaniesInput> {
  private readonly completed = new ListCompaniesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperListCompaniesTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<ListCompaniesInput> {
    const operation = newListCompaniesStep<ListCompaniesInput>({
      stepType: 'CopperListCompanies',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "List Copper companies." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class ListCompaniesCompleted implements Step<QueryResult<CompaniesPage>> {
  getStepType(): string { return 'CopperListCompaniesCompleted'; }
  execute(context: Context, result: QueryResult<CompaniesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Copper person. */
export class GetPersonFlow implements Flow<GetPersonInput> {
  private readonly completed = new GetPersonCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperGetPersonTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<GetPersonInput> {
    const operation = newGetPersonStep<GetPersonInput>({
      stepType: 'CopperGetPerson',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Read Copper person." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class GetPersonCompleted implements Step<QueryResult<PersonMetadata>> {
  getStepType(): string { return 'CopperGetPersonCompleted'; }
  execute(context: Context, result: QueryResult<PersonMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Copper people. */
export class ListPeopleFlow implements Flow<ListPeopleInput> {
  private readonly completed = new ListPeopleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperListPeopleTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<ListPeopleInput> {
    const operation = newListPeopleStep<ListPeopleInput>({
      stepType: 'CopperListPeople',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "List Copper people." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class ListPeopleCompleted implements Step<QueryResult<PeoplePage>> {
  getStepType(): string { return 'CopperListPeopleCompleted'; }
  execute(context: Context, result: QueryResult<PeoplePage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Copper sources. */
export class ListCustomerSourcesFlow implements Flow<ListCustomerSourcesInput> {
  private readonly completed = new ListCustomerSourcesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperListCustomerSourcesTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<ListCustomerSourcesInput> {
    const operation = newListCustomerSourcesStep<ListCustomerSourcesInput>({
      stepType: 'CopperListCustomerSources',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "List Copper sources." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class ListCustomerSourcesCompleted implements Step<QueryResult<CustomerSourcesList>> {
  getStepType(): string { return 'CopperListCustomerSourcesCompleted'; }
  execute(context: Context, result: QueryResult<CustomerSourcesList>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Copper users. */
export class ListUsersFlow implements Flow<ListUsersInput> {
  private readonly completed = new ListUsersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperListUsersTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<ListUsersInput> {
    const operation = newListUsersStep<ListUsersInput>({
      stepType: 'CopperListUsers',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "List Copper users." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class ListUsersCompleted implements Step<QueryResult<UsersPage>> {
  getStepType(): string { return 'CopperListUsersCompleted'; }
  execute(context: Context, result: QueryResult<UsersPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Copper tasks. */
export class ListTasksFlow implements Flow<ListTasksInput> {
  private readonly completed = new ListTasksCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperListTasksTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<ListTasksInput> {
    const operation = newListTasksStep<ListTasksInput>({
      stepType: 'CopperListTasks',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "List Copper tasks." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class ListTasksCompleted implements Step<QueryResult<TasksPage>> {
  getStepType(): string { return 'CopperListTasksCompleted'; }
  execute(context: Context, result: QueryResult<TasksPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Copper task. */
export class GetTaskFlow implements Flow<GetTaskInput> {
  private readonly completed = new GetTaskCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperGetTaskTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<GetTaskInput> {
    const operation = newGetTaskStep<GetTaskInput>({
      stepType: 'CopperGetTask',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Read Copper task." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class GetTaskCompleted implements Step<QueryResult<TaskMetadata>> {
  getStepType(): string { return 'CopperGetTaskCompleted'; }
  execute(context: Context, result: QueryResult<TaskMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Copper projects. */
export class ListProjectsFlow implements Flow<ListProjectsInput> {
  private readonly completed = new ListProjectsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperListProjectsTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<ListProjectsInput> {
    const operation = newListProjectsStep<ListProjectsInput>({
      stepType: 'CopperListProjects',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "List Copper projects." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class ListProjectsCompleted implements Step<QueryResult<ProjectsPage>> {
  getStepType(): string { return 'CopperListProjectsCompleted'; }
  execute(context: Context, result: QueryResult<ProjectsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Copper project. */
export class GetProjectFlow implements Flow<GetProjectInput> {
  private readonly completed = new GetProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperGetProjectTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<GetProjectInput> {
    const operation = newGetProjectStep<GetProjectInput>({
      stepType: 'CopperGetProject',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Read Copper project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class GetProjectCompleted implements Step<QueryResult<ProjectMetadata>> {
  getStepType(): string { return 'CopperGetProjectCompleted'; }
  execute(context: Context, result: QueryResult<ProjectMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Copper opportunities. */
export class ListOpportunitiesFlow implements Flow<ListOpportunitiesInput> {
  private readonly completed = new ListOpportunitiesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperListOpportunitiesTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<ListOpportunitiesInput> {
    const operation = newListOpportunitiesStep<ListOpportunitiesInput>({
      stepType: 'CopperListOpportunities',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "List Copper opportunities." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class ListOpportunitiesCompleted implements Step<QueryResult<OpportunitiesPage>> {
  getStepType(): string { return 'CopperListOpportunitiesCompleted'; }
  execute(context: Context, result: QueryResult<OpportunitiesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Copper opportunity. */
export class GetOpportunityFlow implements Flow<GetOpportunityInput> {
  private readonly completed = new GetOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperGetOpportunityTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<GetOpportunityInput> {
    const operation = newGetOpportunityStep<GetOpportunityInput>({
      stepType: 'CopperGetOpportunity',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Read Copper opportunity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class GetOpportunityCompleted implements Step<QueryResult<OpportunityMetadata>> {
  getStepType(): string { return 'CopperGetOpportunityCompleted'; }
  execute(context: Context, result: QueryResult<OpportunityMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Copper leads. */
export class ListLeadsFlow implements Flow<ListLeadsInput> {
  private readonly completed = new ListLeadsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperListLeadsTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<ListLeadsInput> {
    const operation = newListLeadsStep<ListLeadsInput>({
      stepType: 'CopperListLeads',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "List Copper leads." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class ListLeadsCompleted implements Step<QueryResult<LeadsPage>> {
  getStepType(): string { return 'CopperListLeadsCompleted'; }
  execute(context: Context, result: QueryResult<LeadsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
