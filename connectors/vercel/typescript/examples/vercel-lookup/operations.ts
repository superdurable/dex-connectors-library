// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newAddProjectDomainStep,
  newCancelDeploymentStep,
  newCreateProjectStep,
  newDeleteDeploymentStep,
  newDeleteProjectStep,
  newGetProjectDomainStep,
  newGetProjectStep,
  newListProjectDomainsStep,
  newListProjectsStep,
  newRemoveProjectDomainStep,
  newUpdateProjectDomainStep,
  newUpdateProjectStep,
  newVerifyProjectDomainStep,
  type CancelDeploymentInput,
  type Connection,
  type CreateProjectInput,
  type DeleteDeploymentInput,
  type DeleteProjectInput,
  type DeletedDeployment,
  type DeletedProject,
  type Deployment,
  type GetProjectInput,
  type ListProjectDomainsInput,
  type ListProjectsInput,
  type Project,
  type ProjectDomain,
  type ProjectDomainInput,
  type ProjectDomainsPage,
  type ProjectsPage,
  type RemovedProjectDomain,
  type UpdateProjectDomainInput,
  type UpdateProjectInput,
} from '@superdurable/connector-vercel';

const ConnectionName = 'vercel';


/** Cancel one pending deployment. */
export class CancelDeploymentFlow implements Flow<CancelDeploymentInput> {
  private readonly completed = new CancelDeploymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelCancelDeploymentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CancelDeploymentInput> {
    const operation = newCancelDeploymentStep<CancelDeploymentInput>({
      stepType: 'VercelCancelDeployment',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Cancel one pending deployment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      canceled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the canceled result."
class CancelDeploymentCompleted implements Step<MutationResult<Deployment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Deployment>>();
  getStepType(): string { return 'VercelCancelDeploymentCompleted'; }
  execute(_context: Context, result: MutationResult<Deployment>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one deployment. */
export class DeleteDeploymentFlow implements Flow<DeleteDeploymentInput> {
  private readonly completed = new DeleteDeploymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelDeleteDeploymentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteDeploymentInput> {
    const operation = newDeleteDeploymentStep<DeleteDeploymentInput>({
      stepType: 'VercelDeleteDeployment',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Delete one deployment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the deleted result."
class DeleteDeploymentCompleted implements Step<MutationResult<DeletedDeployment>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedDeployment>>();
  getStepType(): string { return 'VercelDeleteDeploymentCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedDeployment>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of projects. */
export class ListProjectsFlow implements Flow<ListProjectsInput> {
  private readonly completed = new ListProjectsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelListProjectsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListProjectsInput> {
    const operation = newListProjectsStep<ListProjectsInput>({
      stepType: 'VercelListProjects',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Read one page of projects." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the listed result."
class ListProjectsCompleted implements Step<QueryResult<ProjectsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ProjectsPage>>();
  getStepType(): string { return 'VercelListProjectsCompleted'; }
  execute(_context: Context, result: QueryResult<ProjectsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a project by ID or name. */
export class GetProjectFlow implements Flow<GetProjectInput> {
  private readonly completed = new GetProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelGetProjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetProjectInput> {
    const operation = newGetProjectStep<GetProjectInput>({
      stepType: 'VercelGetProject',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Read a project by ID or name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the found result."
class GetProjectCompleted implements Step<QueryResult<Project>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Project>>();
  getStepType(): string { return 'VercelGetProjectCompleted'; }
  execute(_context: Context, result: QueryResult<Project>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one named project. */
export class CreateProjectFlow implements Flow<CreateProjectInput> {
  private readonly completed = new CreateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelCreateProjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateProjectInput> {
    const operation = newCreateProjectStep<CreateProjectInput>({
      stepType: 'VercelCreateProject',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Create one named project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the created result."
class CreateProjectCompleted implements Step<MutationResult<Project>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Project>>();
  getStepType(): string { return 'VercelCreateProjectCompleted'; }
  execute(_context: Context, result: MutationResult<Project>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a project name. */
export class UpdateProjectFlow implements Flow<UpdateProjectInput> {
  private readonly completed = new UpdateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelUpdateProjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateProjectInput> {
    const operation = newUpdateProjectStep<UpdateProjectInput>({
      stepType: 'VercelUpdateProject',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Replace a project name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the updated result."
class UpdateProjectCompleted implements Step<MutationResult<Project>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Project>>();
  getStepType(): string { return 'VercelUpdateProjectCompleted'; }
  execute(_context: Context, result: MutationResult<Project>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one project. */
export class DeleteProjectFlow implements Flow<DeleteProjectInput> {
  private readonly completed = new DeleteProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelDeleteProjectTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteProjectInput> {
    const operation = newDeleteProjectStep<DeleteProjectInput>({
      stepType: 'VercelDeleteProject',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Delete one project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the deleted result."
class DeleteProjectCompleted implements Step<MutationResult<DeletedProject>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedProject>>();
  getStepType(): string { return 'VercelDeleteProjectCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedProject>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a page of project domain assignments. */
export class ListProjectDomainsFlow implements Flow<ListProjectDomainsInput> {
  private readonly completed = new ListProjectDomainsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelListProjectDomainsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListProjectDomainsInput> {
    const operation = newListProjectDomainsStep<ListProjectDomainsInput>({
      stepType: 'VercelListProjectDomains',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Read a page of project domain assignments." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the listed result."
class ListProjectDomainsCompleted implements Step<QueryResult<ProjectDomainsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ProjectDomainsPage>>();
  getStepType(): string { return 'VercelListProjectDomainsCompleted'; }
  execute(_context: Context, result: QueryResult<ProjectDomainsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one project's domain assignment. */
export class GetProjectDomainFlow implements Flow<ProjectDomainInput> {
  private readonly completed = new GetProjectDomainCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelGetProjectDomainTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ProjectDomainInput> {
    const operation = newGetProjectDomainStep<ProjectDomainInput>({
      stepType: 'VercelGetProjectDomain',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Read one project's domain assignment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the found result."
class GetProjectDomainCompleted implements Step<QueryResult<ProjectDomain>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ProjectDomain>>();
  getStepType(): string { return 'VercelGetProjectDomainCompleted'; }
  execute(_context: Context, result: QueryResult<ProjectDomain>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Assign a domain to a project. */
export class AddProjectDomainFlow implements Flow<ProjectDomainInput> {
  private readonly completed = new AddProjectDomainCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelAddProjectDomainTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ProjectDomainInput> {
    const operation = newAddProjectDomainStep<ProjectDomainInput>({
      stepType: 'VercelAddProjectDomain',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Assign a domain to a project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the added result."
class AddProjectDomainCompleted implements Step<MutationResult<ProjectDomain>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ProjectDomain>>();
  getStepType(): string { return 'VercelAddProjectDomainCompleted'; }
  execute(_context: Context, result: MutationResult<ProjectDomain>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the Git branch assigned to a domain. */
export class UpdateProjectDomainFlow implements Flow<UpdateProjectDomainInput> {
  private readonly completed = new UpdateProjectDomainCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelUpdateProjectDomainTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateProjectDomainInput> {
    const operation = newUpdateProjectDomainStep<UpdateProjectDomainInput>({
      stepType: 'VercelUpdateProjectDomain',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Replace the Git branch assigned to a domain." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the updated result."
class UpdateProjectDomainCompleted implements Step<MutationResult<ProjectDomain>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ProjectDomain>>();
  getStepType(): string { return 'VercelUpdateProjectDomainCompleted'; }
  execute(_context: Context, result: MutationResult<ProjectDomain>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove a domain assignment from a project. */
export class RemoveProjectDomainFlow implements Flow<ProjectDomainInput> {
  private readonly completed = new RemoveProjectDomainCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelRemoveProjectDomainTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ProjectDomainInput> {
    const operation = newRemoveProjectDomainStep<ProjectDomainInput>({
      stepType: 'VercelRemoveProjectDomain',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Remove a domain assignment from a project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the removed result."
class RemoveProjectDomainCompleted implements Step<MutationResult<RemovedProjectDomain>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<RemovedProjectDomain>>();
  getStepType(): string { return 'VercelRemoveProjectDomainCompleted'; }
  execute(_context: Context, result: MutationResult<RemovedProjectDomain>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Verify the project domain DNS challenge. */
export class VerifyProjectDomainFlow implements Flow<ProjectDomainInput> {
  private readonly completed = new VerifyProjectDomainCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'VercelVerifyProjectDomainTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ProjectDomainInput> {
    const operation = newVerifyProjectDomainStep<ProjectDomainInput>({
      stepType: 'VercelVerifyProjectDomain',
      annotations: { groupId: 'vercel', groupLabel: 'Vercel',
        explanation: "Verify the project domain DNS challenge." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      verified: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:vercel group-label:"Vercel"
// dex:explanation text:"Return the verified result."
class VerifyProjectDomainCompleted implements Step<MutationResult<ProjectDomain>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ProjectDomain>>();
  getStepType(): string { return 'VercelVerifyProjectDomainCompleted'; }
  execute(_context: Context, result: MutationResult<ProjectDomain>): StepDecision {
    return gracefulComplete(result.value);
  }
}
