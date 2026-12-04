// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CompanyMetadata,
  type CreateCompanyInput,
  type CreateLeadInput,
  type CreateOpportunityInput,
  type CreatePersonInput,
  type CreateProjectInput,
  type CreateTaskInput,
  type LeadMetadata,
  type OpportunityMetadata,
  type PersonMetadata,
  type ProjectMetadata,
  type TaskMetadata,
  newCreateCompanyStep,
  newCreatePersonStep,
  newCreateTaskStep,
  newCreateProjectStep,
  newCreateOpportunityStep,
  newCreateLeadStep,
} from '@superdurable/connector-copper';

const ConnectionName = 'copper';


/** Create a Copper company. */
export class CreateCompanyFlow implements Flow<CreateCompanyInput> {
  private readonly completed = new CreateCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperCreateCompanyTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<CreateCompanyInput> {
    const operation = newCreateCompanyStep<CreateCompanyInput>({
      stepType: 'CopperCreateCompany',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Create a Copper company." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class CreateCompanyCompleted implements Step<MutationResult<CompanyMetadata>> {
  getStepType(): string { return 'CopperCreateCompanyCompleted'; }
  execute(context: Context, result: MutationResult<CompanyMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Copper person. */
export class CreatePersonFlow implements Flow<CreatePersonInput> {
  private readonly completed = new CreatePersonCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperCreatePersonTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<CreatePersonInput> {
    const operation = newCreatePersonStep<CreatePersonInput>({
      stepType: 'CopperCreatePerson',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Create a Copper person." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class CreatePersonCompleted implements Step<MutationResult<PersonMetadata>> {
  getStepType(): string { return 'CopperCreatePersonCompleted'; }
  execute(context: Context, result: MutationResult<PersonMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Copper task. */
export class CreateTaskFlow implements Flow<CreateTaskInput> {
  private readonly completed = new CreateTaskCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperCreateTaskTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<CreateTaskInput> {
    const operation = newCreateTaskStep<CreateTaskInput>({
      stepType: 'CopperCreateTask',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Create a Copper task." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class CreateTaskCompleted implements Step<MutationResult<TaskMetadata>> {
  getStepType(): string { return 'CopperCreateTaskCompleted'; }
  execute(context: Context, result: MutationResult<TaskMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Copper project. */
export class CreateProjectFlow implements Flow<CreateProjectInput> {
  private readonly completed = new CreateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperCreateProjectTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<CreateProjectInput> {
    const operation = newCreateProjectStep<CreateProjectInput>({
      stepType: 'CopperCreateProject',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Create a Copper project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class CreateProjectCompleted implements Step<MutationResult<ProjectMetadata>> {
  getStepType(): string { return 'CopperCreateProjectCompleted'; }
  execute(context: Context, result: MutationResult<ProjectMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Copper opportunity. */
export class CreateOpportunityFlow implements Flow<CreateOpportunityInput> {
  private readonly completed = new CreateOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperCreateOpportunityTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<CreateOpportunityInput> {
    const operation = newCreateOpportunityStep<CreateOpportunityInput>({
      stepType: 'CopperCreateOpportunity',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Create a Copper opportunity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class CreateOpportunityCompleted implements Step<MutationResult<OpportunityMetadata>> {
  getStepType(): string { return 'CopperCreateOpportunityCompleted'; }
  execute(context: Context, result: MutationResult<OpportunityMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Copper lead. */
export class CreateLeadFlow implements Flow<CreateLeadInput> {
  private readonly completed = new CreateLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperCreateLeadTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<CreateLeadInput> {
    const operation = newCreateLeadStep<CreateLeadInput>({
      stepType: 'CopperCreateLead',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Create a Copper lead." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class CreateLeadCompleted implements Step<MutationResult<LeadMetadata>> {
  getStepType(): string { return 'CopperCreateLeadCompleted'; }
  execute(context: Context, result: MutationResult<LeadMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
