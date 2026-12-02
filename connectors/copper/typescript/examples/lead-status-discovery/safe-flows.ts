// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CompanyMetadata,
  type DeleteCompanyInput,
  type DeleteCompanyOutput,
  type DeleteLeadInput,
  type DeleteLeadOutput,
  type DeleteOpportunityInput,
  type DeleteOpportunityOutput,
  type DeletePersonInput,
  type DeletePersonOutput,
  type DeleteProjectInput,
  type DeleteProjectOutput,
  type DeleteTaskInput,
  type DeleteTaskOutput,
  type LeadMetadata,
  type OpportunityMetadata,
  type PersonMetadata,
  type ProjectMetadata,
  type TaskMetadata,
  type UpdateCompanyInput,
  type UpdateLeadInput,
  type UpdateOpportunityInput,
  type UpdatePersonInput,
  type UpdateProjectInput,
  type UpdateTaskInput,
  newUpdateCompanyStep,
  newDeleteCompanyStep,
  newUpdatePersonStep,
  newDeletePersonStep,
  newUpdateTaskStep,
  newDeleteTaskStep,
  newUpdateProjectStep,
  newDeleteProjectStep,
  newUpdateOpportunityStep,
  newDeleteOpportunityStep,
  newUpdateLeadStep,
  newDeleteLeadStep,
} from '@superdurable/connector-copper';

const ConnectionName = 'copper';


/** Update a Copper company. */
export class UpdateCompanyFlow implements Flow<UpdateCompanyInput> {
  private readonly completed = new UpdateCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperUpdateCompanyTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<UpdateCompanyInput> {
    const operation = newUpdateCompanyStep<UpdateCompanyInput>({
      stepType: 'CopperUpdateCompany',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Update a Copper company." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class UpdateCompanyCompleted implements Step<MutationResult<CompanyMetadata>> {
  getStepType(): string { return 'CopperUpdateCompanyCompleted'; }
  execute(context: Context, result: MutationResult<CompanyMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a Copper company. */
export class DeleteCompanyFlow implements Flow<DeleteCompanyInput> {
  private readonly completed = new DeleteCompanyCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperDeleteCompanyTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<DeleteCompanyInput> {
    const operation = newDeleteCompanyStep<DeleteCompanyInput>({
      stepType: 'CopperDeleteCompany',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Delete a Copper company." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class DeleteCompanyCompleted implements Step<MutationResult<DeleteCompanyOutput>> {
  getStepType(): string { return 'CopperDeleteCompanyCompleted'; }
  execute(context: Context, result: MutationResult<DeleteCompanyOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Copper person. */
export class UpdatePersonFlow implements Flow<UpdatePersonInput> {
  private readonly completed = new UpdatePersonCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperUpdatePersonTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<UpdatePersonInput> {
    const operation = newUpdatePersonStep<UpdatePersonInput>({
      stepType: 'CopperUpdatePerson',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Update a Copper person." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class UpdatePersonCompleted implements Step<MutationResult<PersonMetadata>> {
  getStepType(): string { return 'CopperUpdatePersonCompleted'; }
  execute(context: Context, result: MutationResult<PersonMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a Copper person. */
export class DeletePersonFlow implements Flow<DeletePersonInput> {
  private readonly completed = new DeletePersonCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperDeletePersonTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<DeletePersonInput> {
    const operation = newDeletePersonStep<DeletePersonInput>({
      stepType: 'CopperDeletePerson',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Delete a Copper person." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class DeletePersonCompleted implements Step<MutationResult<DeletePersonOutput>> {
  getStepType(): string { return 'CopperDeletePersonCompleted'; }
  execute(context: Context, result: MutationResult<DeletePersonOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Copper task. */
export class UpdateTaskFlow implements Flow<UpdateTaskInput> {
  private readonly completed = new UpdateTaskCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperUpdateTaskTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<UpdateTaskInput> {
    const operation = newUpdateTaskStep<UpdateTaskInput>({
      stepType: 'CopperUpdateTask',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Update a Copper task." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class UpdateTaskCompleted implements Step<MutationResult<TaskMetadata>> {
  getStepType(): string { return 'CopperUpdateTaskCompleted'; }
  execute(context: Context, result: MutationResult<TaskMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a Copper task. */
export class DeleteTaskFlow implements Flow<DeleteTaskInput> {
  private readonly completed = new DeleteTaskCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperDeleteTaskTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<DeleteTaskInput> {
    const operation = newDeleteTaskStep<DeleteTaskInput>({
      stepType: 'CopperDeleteTask',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Delete a Copper task." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class DeleteTaskCompleted implements Step<MutationResult<DeleteTaskOutput>> {
  getStepType(): string { return 'CopperDeleteTaskCompleted'; }
  execute(context: Context, result: MutationResult<DeleteTaskOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Copper project. */
export class UpdateProjectFlow implements Flow<UpdateProjectInput> {
  private readonly completed = new UpdateProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperUpdateProjectTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<UpdateProjectInput> {
    const operation = newUpdateProjectStep<UpdateProjectInput>({
      stepType: 'CopperUpdateProject',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Update a Copper project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class UpdateProjectCompleted implements Step<MutationResult<ProjectMetadata>> {
  getStepType(): string { return 'CopperUpdateProjectCompleted'; }
  execute(context: Context, result: MutationResult<ProjectMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a Copper project. */
export class DeleteProjectFlow implements Flow<DeleteProjectInput> {
  private readonly completed = new DeleteProjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperDeleteProjectTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<DeleteProjectInput> {
    const operation = newDeleteProjectStep<DeleteProjectInput>({
      stepType: 'CopperDeleteProject',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Delete a Copper project." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class DeleteProjectCompleted implements Step<MutationResult<DeleteProjectOutput>> {
  getStepType(): string { return 'CopperDeleteProjectCompleted'; }
  execute(context: Context, result: MutationResult<DeleteProjectOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Copper opportunity. */
export class UpdateOpportunityFlow implements Flow<UpdateOpportunityInput> {
  private readonly completed = new UpdateOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperUpdateOpportunityTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<UpdateOpportunityInput> {
    const operation = newUpdateOpportunityStep<UpdateOpportunityInput>({
      stepType: 'CopperUpdateOpportunity',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Update a Copper opportunity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class UpdateOpportunityCompleted implements Step<MutationResult<OpportunityMetadata>> {
  getStepType(): string { return 'CopperUpdateOpportunityCompleted'; }
  execute(context: Context, result: MutationResult<OpportunityMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a Copper opportunity. */
export class DeleteOpportunityFlow implements Flow<DeleteOpportunityInput> {
  private readonly completed = new DeleteOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperDeleteOpportunityTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<DeleteOpportunityInput> {
    const operation = newDeleteOpportunityStep<DeleteOpportunityInput>({
      stepType: 'CopperDeleteOpportunity',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Delete a Copper opportunity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class DeleteOpportunityCompleted implements Step<MutationResult<DeleteOpportunityOutput>> {
  getStepType(): string { return 'CopperDeleteOpportunityCompleted'; }
  execute(context: Context, result: MutationResult<DeleteOpportunityOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Copper lead. */
export class UpdateLeadFlow implements Flow<UpdateLeadInput> {
  private readonly completed = new UpdateLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperUpdateLeadTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<UpdateLeadInput> {
    const operation = newUpdateLeadStep<UpdateLeadInput>({
      stepType: 'CopperUpdateLead',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Update a Copper lead." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class UpdateLeadCompleted implements Step<MutationResult<LeadMetadata>> {
  getStepType(): string { return 'CopperUpdateLeadCompleted'; }
  execute(context: Context, result: MutationResult<LeadMetadata>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a Copper lead. */
export class DeleteLeadFlow implements Flow<DeleteLeadInput> {
  private readonly completed = new DeleteLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'CopperDeleteLeadTypeScript'; }
  /** Register the Copper operation and completion Steps. */
  getSteps(): StepList<DeleteLeadInput> {
    const operation = newDeleteLeadStep<DeleteLeadInput>({
      stepType: 'CopperDeleteLead',
      annotations: { groupId: 'copper', groupLabel: 'Copper', explanation: "Delete a Copper lead." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:copper group-label:"Copper"
// dex:explanation text:"Return the successful result."
class DeleteLeadCompleted implements Step<MutationResult<DeleteLeadOutput>> {
  getStepType(): string { return 'CopperDeleteLeadCompleted'; }
  execute(context: Context, result: MutationResult<DeleteLeadOutput>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
