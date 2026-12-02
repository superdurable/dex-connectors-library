// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListRecordsStep,
  type ListRecordsInput,
  type RecordsPage,
  newGetRecordStep,
  type GetRecordInput,
  type SellRecord,
  newCreateRecordStep,
  type CreateRecordInput,
  newUpdateRecordStep,
  type UpdateRecordInput,
  newDeleteRecordStep,
  type DeleteRecordInput,
  type DeleteRecordOutput,
  newCreateLeadStep,
  type CreateLeadInput,
  type LeadMetadata,
  newUpdateLeadStep,
  type UpdateLeadInput,
  newDeleteLeadStep,
  type DeleteLeadInput,
  type DeleteLeadOutput,
} from '@superdurable/connector-zendesk-sell';

const ConnectionName = 'zendesk-sell';


/** List a page of Sell contacts, deals, tasks, or notes. */
export class ListRecordsFlow implements Flow<ListRecordsInput> {
  private readonly completed = new ListRecordsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSellListRecordsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListRecordsInput> {
    const operation = newListRecordsStep<ListRecordsInput>({
      stepType: 'ZendeskSellListRecords',
      annotations: { groupId: 'zendesk-sell', groupLabel: 'ZendeskSell',
        explanation: 'List a page of Sell contacts, deals, tasks, or notes.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-sell group-label:"ZendeskSell"
// dex:explanation text:"Return the listed result."
class ListRecordsCompleted implements Step<QueryResult<RecordsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<RecordsPage>>();
  getStepType(): string { return 'ZendeskSellListRecordsCompleted'; }
  execute(_context: Context, result: QueryResult<RecordsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a Sell contact, deal, task, or note. */
export class GetRecordFlow implements Flow<GetRecordInput> {
  private readonly completed = new GetRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSellGetRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetRecordInput> {
    const operation = newGetRecordStep<GetRecordInput>({
      stepType: 'ZendeskSellGetRecord',
      annotations: { groupId: 'zendesk-sell', groupLabel: 'ZendeskSell',
        explanation: 'Read a Sell contact, deal, task, or note.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-sell group-label:"ZendeskSell"
// dex:explanation text:"Return the found result."
class GetRecordCompleted implements Step<QueryResult<SellRecord>> {
  readonly inputCodec = jsonCodec<QueryResult<SellRecord>>();
  getStepType(): string { return 'ZendeskSellGetRecordCompleted'; }
  execute(_context: Context, result: QueryResult<SellRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a Sell contact, deal, task, or note. */
export class CreateRecordFlow implements Flow<CreateRecordInput> {
  private readonly completed = new CreateRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSellCreateRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateRecordInput> {
    const operation = newCreateRecordStep<CreateRecordInput>({
      stepType: 'ZendeskSellCreateRecord',
      annotations: { groupId: 'zendesk-sell', groupLabel: 'ZendeskSell',
        explanation: 'Create a Sell contact, deal, task, or note.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-sell group-label:"ZendeskSell"
// dex:explanation text:"Return the created result."
class CreateRecordCompleted implements Step<MutationResult<SellRecord>> {
  readonly inputCodec = jsonCodec<MutationResult<SellRecord>>();
  getStepType(): string { return 'ZendeskSellCreateRecordCompleted'; }
  execute(_context: Context, result: MutationResult<SellRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set fields on an existing Sell record. */
export class UpdateRecordFlow implements Flow<UpdateRecordInput> {
  private readonly completed = new UpdateRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSellUpdateRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateRecordInput> {
    const operation = newUpdateRecordStep<UpdateRecordInput>({
      stepType: 'ZendeskSellUpdateRecord',
      annotations: { groupId: 'zendesk-sell', groupLabel: 'ZendeskSell',
        explanation: 'Set fields on an existing Sell record.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-sell group-label:"ZendeskSell"
// dex:explanation text:"Return the updated result."
class UpdateRecordCompleted implements Step<MutationResult<SellRecord>> {
  readonly inputCodec = jsonCodec<MutationResult<SellRecord>>();
  getStepType(): string { return 'ZendeskSellUpdateRecordCompleted'; }
  execute(_context: Context, result: MutationResult<SellRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an existing Sell record. */
export class DeleteRecordFlow implements Flow<DeleteRecordInput> {
  private readonly completed = new DeleteRecordCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSellDeleteRecordTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteRecordInput> {
    const operation = newDeleteRecordStep<DeleteRecordInput>({
      stepType: 'ZendeskSellDeleteRecord',
      annotations: { groupId: 'zendesk-sell', groupLabel: 'ZendeskSell',
        explanation: 'Delete an existing Sell record.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-sell group-label:"ZendeskSell"
// dex:explanation text:"Return the deleted result."
class DeleteRecordCompleted implements Step<MutationResult<DeleteRecordOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteRecordOutput>>();
  getStepType(): string { return 'ZendeskSellDeleteRecordCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteRecordOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a Sell lead. */
export class CreateLeadFlow implements Flow<CreateLeadInput> {
  private readonly completed = new CreateLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSellCreateLeadTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateLeadInput> {
    const operation = newCreateLeadStep<CreateLeadInput>({
      stepType: 'ZendeskSellCreateLead',
      annotations: { groupId: 'zendesk-sell', groupLabel: 'ZendeskSell',
        explanation: 'Create a Sell lead.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-sell group-label:"ZendeskSell"
// dex:explanation text:"Return the created result."
class CreateLeadCompleted implements Step<MutationResult<LeadMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<LeadMetadata>>();
  getStepType(): string { return 'ZendeskSellCreateLeadCompleted'; }
  execute(_context: Context, result: MutationResult<LeadMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set fields on an existing Sell lead. */
export class UpdateLeadFlow implements Flow<UpdateLeadInput> {
  private readonly completed = new UpdateLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSellUpdateLeadTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateLeadInput> {
    const operation = newUpdateLeadStep<UpdateLeadInput>({
      stepType: 'ZendeskSellUpdateLead',
      annotations: { groupId: 'zendesk-sell', groupLabel: 'ZendeskSell',
        explanation: 'Set fields on an existing Sell lead.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-sell group-label:"ZendeskSell"
// dex:explanation text:"Return the updated result."
class UpdateLeadCompleted implements Step<MutationResult<LeadMetadata>> {
  readonly inputCodec = jsonCodec<MutationResult<LeadMetadata>>();
  getStepType(): string { return 'ZendeskSellUpdateLeadCompleted'; }
  execute(_context: Context, result: MutationResult<LeadMetadata>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete an existing Sell lead. */
export class DeleteLeadFlow implements Flow<DeleteLeadInput> {
  private readonly completed = new DeleteLeadCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ZendeskSellDeleteLeadTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteLeadInput> {
    const operation = newDeleteLeadStep<DeleteLeadInput>({
      stepType: 'ZendeskSellDeleteLead',
      annotations: { groupId: 'zendesk-sell', groupLabel: 'ZendeskSell',
        explanation: 'Delete an existing Sell lead.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:zendesk-sell group-label:"ZendeskSell"
// dex:explanation text:"Return the deleted result."
class DeleteLeadCompleted implements Step<MutationResult<DeleteLeadOutput>> {
  readonly inputCodec = jsonCodec<MutationResult<DeleteLeadOutput>>();
  getStepType(): string { return 'ZendeskSellDeleteLeadCompleted'; }
  execute(_context: Context, result: MutationResult<DeleteLeadOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}
