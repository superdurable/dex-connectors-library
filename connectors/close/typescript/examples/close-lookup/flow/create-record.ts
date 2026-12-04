// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  forceFail,
  goTo,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type Operations,
  type Lead,
  type Contact,
  type Task,
  type Note,
  type EmailActivity,
  type SMSActivity,
  newCreateLeadStep,
  type CreateLeadInput,
  newCreateContactStep,
  type CreateContactInput,
  newCreateTaskStep,
  type CreateTaskInput,
  newCreateNoteStep,
  type CreateNoteInput,
  newCreateEmailStep,
  type CreateEmailInput,
  newCreateSMSStep,
  type CreateSMSInput,
} from '@superdurable/connector-close';
type RecordResult = Lead | Contact | Task | Note | EmailActivity | SMSActivity;
interface CreateRecordRequest {
  resource: string;
  leadId?: string;
  text: string;
  sender?: string;
  recipient?: string;
}
const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Create a Close record or a message draft."
class SelectCreateRecord implements Step<CreateRecordRequest> {
  readonly inputCodec = jsonCodec<CreateRecordRequest>();
  getStepType(): string {
    return 'SelectCloseCreateRecord';
  }
  execute(_context: Context, input: CreateRecordRequest): StepDecision {
    switch (input.resource) {
      case 'lead':
        return goTo(new StepRef('CreateLead'), { name: input.text });
      case 'contact':
        return goTo(new StepRef('CreateContact'), { leadId: input.leadId, name: input.text });
      case 'task':
        return goTo(new StepRef('CreateTask'), { leadId: input.leadId, text: input.text });
      case 'note':
        return goTo(new StepRef('CreateNote'), { leadId: input.leadId, note: input.text });
      case 'email':
        return goTo(new StepRef('CreateEmail'), {
          leadId: input.leadId,
          status: 'draft',
          to: [input.recipient],
          subject: input.text,
          bodyText: input.text,
        });
      case 'sms':
        return goTo(new StepRef('CreateSMS'), {
          leadId: input.leadId,
          status: 'draft',
          localPhone: input.sender,
          remotePhone: input.recipient,
          text: input.text,
        });
      default:
        return forceFail('Unknown Close record type');
    }
  }
}
// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Return the record confirmed by Close."
class ReturnCreateRecord implements Step<MutationResult<RecordResult>> {
  readonly inputCodec = jsonCodec<MutationResult<RecordResult>>();
  getStepType(): string {
    return 'ReturnCloseCreateRecord';
  }
  execute(_context: Context, result: MutationResult<RecordResult>): StepDecision {
    return gracefulComplete(result.value);
  }
}
/** Create a Close record or a message draft. */
export class CreateRecordFlow implements Flow<CreateRecordRequest> {
  private readonly select = new SelectCreateRecord();
  private readonly complete = new ReturnCreateRecord();
  private readonly createLead;
  private readonly createContact;
  private readonly createTask;
  private readonly createNote;
  private readonly createEmail;
  private readonly createSMS;

  /** Register the provider Mutations for the saved Close connection. */
  constructor(connection: Connection<Operations>) {
    this.createLead = newCreateLeadStep<CreateLeadInput>({
      stepType: 'CreateLead',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCloseCreateRecord'),
      annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Create the requested lead.' },
    });
    this.createContact = newCreateContactStep<CreateContactInput>({
      stepType: 'CreateContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCloseCreateRecord'),
      annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Create the requested contact.' },
    });
    this.createTask = newCreateTaskStep<CreateTaskInput>({
      stepType: 'CreateTask',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCloseCreateRecord'),
      annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Create the requested task.' },
    });
    this.createNote = newCreateNoteStep<CreateNoteInput>({
      stepType: 'CreateNote',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCloseCreateRecord'),
      annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Create the requested note.' },
    });
    this.createEmail = newCreateEmailStep<CreateEmailInput>({
      stepType: 'CreateEmail',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCloseCreateRecord'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Create the requested email draft.',
      },
    });
    this.createSMS = newCreateSMSStep<CreateSMSInput>({
      stepType: 'CreateSMS',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCloseCreateRecord'),
      annotations: { groupId: 'close', groupLabel: 'Close', explanation: 'Create the requested sms draft.' },
    });
  }
  /** Stable Flow identity for the Worker. */
  getFlowType(): string {
    return 'CloseCreateRecordTypeScript';
  }
  /** Register provider Steps and completion. */
  getSteps(): StepList<CreateRecordRequest> {
    return StepList.startStep(this.select).otherSteps(
      this.createLead,
      this.createContact,
      this.createTask,
      this.createNote,
      this.createEmail,
      this.createSMS,
      this.complete,
    );
  }
  /** Return the record as a Flow result. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
