// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateContactStep,
  newCreateOpportunityStep,
  newCreateRecordStep,
  newDeleteContactStep,
  newDeleteOpportunityStep,
  newDeleteRecordStep,
  newGetContactStep,
  newGetOpportunityStep,
  newGetRecordStep,
  newListContactsStep,
  newListOpportunitiesStep,
  newListRecordsStep,
  newUpdateContactStep,
  newUpdateOpportunityStep,
  newUpdateRecordStep,
  type Connection,
  type Contact,
  type ContactsPage,
  type CreateContactInput,
  type CreateOpportunityInput,
  type CreateRecordInput,
  type CreatedContact,
  type CreatedOpportunity,
  type CreatedRecord,
  type DeleteContactInput,
  type DeleteOpportunityInput,
  type DeleteRecordInput,
  type DeletedContact,
  type DeletedOpportunity,
  type DeletedRecord,
  type GetContactInput,
  type GetOpportunityInput,
  type GetRecordInput,
  type ListContactsInput,
  type ListOpportunitiesInput,
  type ListRecordsInput,
  type OpportunitiesPage,
  type Opportunity,
  type Record,
  type RecordsPage,
  type UpdateContactInput,
  type UpdateOpportunityInput,
  type UpdateRecordInput,
  type UpdatedContact,
  type UpdatedOpportunity,
  type UpdatedRecord,
} from '@superdurable/connector-odoo';

const ConnectionName = 'odoo';


/** List a bounded page of Odoo contacts. */
export class ListContactsFlow implements Flow<ListContactsInput> {
  private readonly completed = new ListContactsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooListContactsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListContactsInput> {
    const operation = newListContactsStep<ListContactsInput>({
      stepType: 'OdooListContacts',
      inputCodec: exactIntegerJSONCodec<ListContactsInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "List a bounded page of Odoo contacts." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the listed result."
class ListContactsCompleted implements Step<QueryResult<ContactsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ContactsPage>>();
  getStepType(): string { return 'OdooListContactsCompleted'; }
  execute(_context: Context, result: QueryResult<ContactsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one Odoo contact by numeric ID. */
export class GetContactFlow implements Flow<GetContactInput> {
  private readonly completed = new GetContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooGetContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetContactInput> {
    const operation = newGetContactStep<GetContactInput>({
      stepType: 'OdooGetContact',
      inputCodec: exactIntegerJSONCodec<GetContactInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Read one Odoo contact by numeric ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the found result."
class GetContactCompleted implements Step<QueryResult<Contact>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Contact>>();
  getStepType(): string { return 'OdooGetContactCompleted'; }
  execute(_context: Context, result: QueryResult<Contact>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one Odoo contact. */
export class CreateContactFlow implements Flow<CreateContactInput> {
  private readonly completed = new CreateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooCreateContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateContactInput> {
    const operation = newCreateContactStep<CreateContactInput>({
      stepType: 'OdooCreateContact',
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Create one Odoo contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the created result."
class CreateContactCompleted implements Step<MutationResult<CreatedContact>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedContact>>();
  getStepType(): string { return 'OdooCreateContactCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedContact>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set a contact's name, email, and phone. */
export class UpdateContactFlow implements Flow<UpdateContactInput> {
  private readonly completed = new UpdateContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooUpdateContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateContactInput> {
    const operation = newUpdateContactStep<UpdateContactInput>({
      stepType: 'OdooUpdateContact',
      inputCodec: exactIntegerJSONCodec<UpdateContactInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Set a contact's name, email, and phone." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the updated result."
class UpdateContactCompleted implements Step<MutationResult<UpdatedContact>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<UpdatedContact>>();
  getStepType(): string { return 'OdooUpdateContactCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedContact>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one Odoo contact. */
export class DeleteContactFlow implements Flow<DeleteContactInput> {
  private readonly completed = new DeleteContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooDeleteContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteContactInput> {
    const operation = newDeleteContactStep<DeleteContactInput>({
      stepType: 'OdooDeleteContact',
      inputCodec: exactIntegerJSONCodec<DeleteContactInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Delete one Odoo contact." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the deleted result."
class DeleteContactCompleted implements Step<MutationResult<DeletedContact>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedContact>>();
  getStepType(): string { return 'OdooDeleteContactCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedContact>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List a bounded page of CRM opportunities. */
export class ListOpportunitiesFlow implements Flow<ListOpportunitiesInput> {
  private readonly completed = new ListOpportunitiesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooListOpportunitiesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListOpportunitiesInput> {
    const operation = newListOpportunitiesStep<ListOpportunitiesInput>({
      stepType: 'OdooListOpportunities',
      inputCodec: exactIntegerJSONCodec<ListOpportunitiesInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "List a bounded page of CRM opportunities." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the listed result."
class ListOpportunitiesCompleted implements Step<QueryResult<OpportunitiesPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<OpportunitiesPage>>();
  getStepType(): string { return 'OdooListOpportunitiesCompleted'; }
  execute(_context: Context, result: QueryResult<OpportunitiesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one CRM opportunity. */
export class GetOpportunityFlow implements Flow<GetOpportunityInput> {
  private readonly completed = new GetOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooGetOpportunityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetOpportunityInput> {
    const operation = newGetOpportunityStep<GetOpportunityInput>({
      stepType: 'OdooGetOpportunity',
      inputCodec: exactIntegerJSONCodec<GetOpportunityInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Read one CRM opportunity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the found result."
class GetOpportunityCompleted implements Step<QueryResult<Opportunity>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Opportunity>>();
  getStepType(): string { return 'OdooGetOpportunityCompleted'; }
  execute(_context: Context, result: QueryResult<Opportunity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one CRM opportunity. */
export class CreateOpportunityFlow implements Flow<CreateOpportunityInput> {
  private readonly completed = new CreateOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooCreateOpportunityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateOpportunityInput> {
    const operation = newCreateOpportunityStep<CreateOpportunityInput>({
      stepType: 'OdooCreateOpportunity',
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Create one CRM opportunity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the created result."
class CreateOpportunityCompleted implements Step<MutationResult<CreatedOpportunity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedOpportunity>>();
  getStepType(): string { return 'OdooCreateOpportunityCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedOpportunity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set an opportunity's title, email, and phone. */
export class UpdateOpportunityFlow implements Flow<UpdateOpportunityInput> {
  private readonly completed = new UpdateOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooUpdateOpportunityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateOpportunityInput> {
    const operation = newUpdateOpportunityStep<UpdateOpportunityInput>({
      stepType: 'OdooUpdateOpportunity',
      inputCodec: exactIntegerJSONCodec<UpdateOpportunityInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Set an opportunity's title, email, and phone." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the updated result."
class UpdateOpportunityCompleted implements Step<MutationResult<UpdatedOpportunity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<UpdatedOpportunity>>();
  getStepType(): string { return 'OdooUpdateOpportunityCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedOpportunity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one CRM opportunity. */
export class DeleteOpportunityFlow implements Flow<DeleteOpportunityInput> {
  private readonly completed = new DeleteOpportunityCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooDeleteOpportunityTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteOpportunityInput> {
    const operation = newDeleteOpportunityStep<DeleteOpportunityInput>({
      stepType: 'OdooDeleteOpportunity',
      inputCodec: exactIntegerJSONCodec<DeleteOpportunityInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Delete one CRM opportunity." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the deleted result."
class DeleteOpportunityCompleted implements Step<MutationResult<DeletedOpportunity>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedOpportunity>>();
  getStepType(): string { return 'OdooDeleteOpportunityCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedOpportunity>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List a bounded page of selected Odoo records. */
export class ListRecordsFlow implements Flow<ListRecordsInput> {
  private readonly completed = new ListRecordsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooListRecordsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListRecordsInput> {
    const operation = newListRecordsStep<ListRecordsInput>({
      stepType: 'OdooListRecords',
      inputCodec: exactIntegerJSONCodec<ListRecordsInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "List a bounded page of selected Odoo records." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the listed result."
class ListRecordsCompleted implements Step<QueryResult<RecordsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<RecordsPage>>();
  getStepType(): string { return 'OdooListRecordsCompleted'; }
  execute(_context: Context, result: QueryResult<RecordsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read selected fields from one Odoo record. */
export class GetRecordFlow implements Flow<GetRecordInput> {
  private readonly completed = new GetRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooGetRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetRecordInput> {
    const operation = newGetRecordStep<GetRecordInput>({
      stepType: 'OdooGetRecord',
      inputCodec: exactIntegerJSONCodec<GetRecordInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Read selected fields from one Odoo record." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the found result."
class GetRecordCompleted implements Step<QueryResult<Record>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Record>>();
  getStepType(): string { return 'OdooGetRecordCompleted'; }
  execute(_context: Context, result: QueryResult<Record>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one selected Odoo record. */
export class CreateRecordFlow implements Flow<CreateRecordInput> {
  private readonly completed = new CreateRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooCreateRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateRecordInput> {
    const operation = newCreateRecordStep<CreateRecordInput>({
      stepType: 'OdooCreateRecord',
      inputCodec: exactIntegerJSONCodec<CreateRecordInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Create one selected Odoo record." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the created result."
class CreateRecordCompleted implements Step<MutationResult<CreatedRecord>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedRecord>>();
  getStepType(): string { return 'OdooCreateRecordCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set selected fields on one Odoo record. */
export class UpdateRecordFlow implements Flow<UpdateRecordInput> {
  private readonly completed = new UpdateRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooUpdateRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateRecordInput> {
    const operation = newUpdateRecordStep<UpdateRecordInput>({
      stepType: 'OdooUpdateRecord',
      inputCodec: exactIntegerJSONCodec<UpdateRecordInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Set selected fields on one Odoo record." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the updated result."
class UpdateRecordCompleted implements Step<MutationResult<UpdatedRecord>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<UpdatedRecord>>();
  getStepType(): string { return 'OdooUpdateRecordCompleted'; }
  execute(_context: Context, result: MutationResult<UpdatedRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one selected Odoo record. */
export class DeleteRecordFlow implements Flow<DeleteRecordInput> {
  private readonly completed = new DeleteRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'OdooDeleteRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteRecordInput> {
    const operation = newDeleteRecordStep<DeleteRecordInput>({
      stepType: 'OdooDeleteRecord',
      inputCodec: exactIntegerJSONCodec<DeleteRecordInput>(),
      annotations: { groupId: 'odoo', groupLabel: 'Odoo',
        explanation: "Delete one selected Odoo record." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:odoo group-label:"Odoo"
// dex:explanation text:"Return the deleted result."
class DeleteRecordCompleted implements Step<MutationResult<DeletedRecord>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedRecord>>();
  getStepType(): string { return 'OdooDeleteRecordCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}
