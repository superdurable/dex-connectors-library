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
  newUpdateLeadStep,
  type UpdateLeadInput,
  type Lead,
  newUpdateContactStep,
  type UpdateContactInput,
  type Contact,
  newUpdateTaskStep,
  type UpdateTaskInput,
  type Task,
  newUpdateNoteStep,
  type UpdateNoteInput,
  type Note,
  newUpdateEmailDraftStep,
  type UpdateEmailDraftInput,
  type EmailActivity,
  newUpdateSMSDraftStep,
  type UpdateSMSDraftInput,
  type SMSActivity,
  newUpdateMeetingStep,
  type UpdateMeetingInput,
  type MeetingActivity,
} from '@superdurable/connector-close';

type UpdatedRecord = Lead | Contact | Task | Note | EmailActivity | SMSActivity | MeetingActivity;

interface UpdateSelection {
  resource: string;
  resourceId: string;
  replacement: string;
}
const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Select the field update for the requested resource."
class SelectUpdate implements Step<UpdateSelection> {
  readonly inputCodec = jsonCodec<UpdateSelection>();
  getStepType(): string {
    return 'SelectCloseUpdate';
  }
  execute(_context: Context, input: UpdateSelection): StepDecision {
    switch (input.resource) {
      case 'lead':
        return goTo(new StepRef('UpdateLead'), { leadId: input.resourceId, name: input.replacement });
      case 'contact':
        return goTo(new StepRef('UpdateContact'), { contactId: input.resourceId, name: input.replacement });
      case 'task':
        return goTo(new StepRef('UpdateTask'), { taskId: input.resourceId, text: input.replacement });
      case 'note':
        return goTo(new StepRef('UpdateNote'), { noteId: input.resourceId, note: input.replacement });
      case 'email':
        return goTo(new StepRef('UpdateEmailDraft'), {
          emailId: input.resourceId,
          subject: input.replacement,
        });
      case 'sms':
        return goTo(new StepRef('UpdateSMSDraft'), { smsId: input.resourceId, text: input.replacement });
      case 'meeting':
        return goTo(new StepRef('UpdateMeeting'), {
          meetingId: input.resourceId,
          userNoteHTML: input.replacement,
        });
      default:
        return forceFail('Unknown Close resource selection');
    }
  }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Return the updated record confirmed by Close."
class ReturnUpdate implements Step<MutationResult<UpdatedRecord>> {
  readonly inputCodec = jsonCodec<MutationResult<UpdatedRecord>>();
  getStepType(): string {
    return 'ReturnCloseUpdate';
  }
  execute(_context: Context, result: MutationResult<UpdatedRecord>): StepDecision {
    return gracefulComplete(result.value);
  }
}

/** Update the selected record's name, text or meeting note on the named connection. */
export class ResourceUpdateFlow implements Flow<UpdateSelection> {
  private readonly select = new SelectUpdate();
  private readonly complete = new ReturnUpdate();
  private readonly updateLead;
  private readonly updateContact;
  private readonly updateTask;
  private readonly updateNote;
  private readonly updateEmailDraft;
  private readonly updateSMSDraft;
  private readonly updateMeeting;

  /** Bind the resource-specific update Steps at Worker registration. */
  constructor(connection: Connection<Operations>) {
    this.updateLead = newUpdateLeadStep<UpdateLeadInput>({
      stepType: 'UpdateLead',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnCloseUpdate'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Replace the selected name field on the Lead.',
      },
    });
    this.updateContact = newUpdateContactStep<UpdateContactInput>({
      stepType: 'UpdateContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnCloseUpdate'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Replace the selected name field on the Contact.',
      },
    });
    this.updateTask = newUpdateTaskStep<UpdateTaskInput>({
      stepType: 'UpdateTask',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnCloseUpdate'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Replace the selected text field on the Task.',
      },
    });
    this.updateNote = newUpdateNoteStep<UpdateNoteInput>({
      stepType: 'UpdateNote',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnCloseUpdate'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Replace the selected note field on the Note.',
      },
    });
    this.updateEmailDraft = newUpdateEmailDraftStep<UpdateEmailDraftInput>({
      stepType: 'UpdateEmailDraft',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnCloseUpdate'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Replace the selected subject field on the EmailDraft.',
      },
    });
    this.updateSMSDraft = newUpdateSMSDraftStep<UpdateSMSDraftInput>({
      stepType: 'UpdateSMSDraft',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnCloseUpdate'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Replace the selected text field on the SMSDraft.',
      },
    });
    this.updateMeeting = newUpdateMeetingStep<UpdateMeetingInput>({
      stepType: 'UpdateMeeting',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnCloseUpdate'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Replace the selected userNoteHTML field on the Meeting.',
      },
    });
  }
  /** Stable Flow identity for Dex Web and the starter. */
  getFlowType(): string {
    return 'CloseResourceUpdateTypeScript';
  }
  /** Register each update route and the completed record. */
  getSteps(): StepList<UpdateSelection> {
    return StepList.startStep(this.select).otherSteps(
      this.updateLead,
      this.updateContact,
      this.updateTask,
      this.updateNote,
      this.updateEmailDraft,
      this.updateSMSDraft,
      this.updateMeeting,
      this.complete,
    );
  }
  /** The updated record is returned as the Flow result. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
