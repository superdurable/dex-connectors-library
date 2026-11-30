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
  newDeleteLeadStep,
  type DeleteLeadInput,
  newDeleteContactStep,
  type DeleteContactInput,
  newDeleteOpportunityStep,
  type DeleteOpportunityInput,
  newDeleteTaskStep,
  type DeleteTaskInput,
  newDeleteNoteStep,
  type DeleteNoteInput,
  newDeleteCallStep,
  type DeleteCallInput,
  newDeleteEmailStep,
  type DeleteEmailInput,
  newDeleteSMSStep,
  type DeleteSMSInput,
  newDeleteMeetingStep,
  type DeleteMeetingInput,
} from '@superdurable/connector-close';

interface DeletionSelection {
  resource: string;
  resourceId: string;
}
const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Select the deletion Step for the requested resource."
class SelectDeletion implements Step<DeletionSelection> {
  readonly inputCodec = jsonCodec<DeletionSelection>();
  getStepType(): string {
    return 'SelectCloseDeletion';
  }
  execute(_context: Context, input: DeletionSelection): StepDecision {
    switch (input.resource) {
      case 'lead':
        return goTo(new StepRef('DeleteLead'), { leadId: input.resourceId });
      case 'contact':
        return goTo(new StepRef('DeleteContact'), { contactId: input.resourceId });
      case 'opportunity':
        return goTo(new StepRef('DeleteOpportunity'), { opportunityId: input.resourceId });
      case 'task':
        return goTo(new StepRef('DeleteTask'), { taskId: input.resourceId });
      case 'note':
        return goTo(new StepRef('DeleteNote'), { noteId: input.resourceId });
      case 'call':
        return goTo(new StepRef('DeleteCall'), { callId: input.resourceId });
      case 'email':
        return goTo(new StepRef('DeleteEmail'), { emailId: input.resourceId });
      case 'sms':
        return goTo(new StepRef('DeleteSMS'), { smsId: input.resourceId });
      case 'meeting':
        return goTo(new StepRef('DeleteMeeting'), { meetingId: input.resourceId });
      default:
        return forceFail('Unknown Close resource selection');
    }
  }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Return the ID of the resource whose absence Close confirmed."
class ReturnDeletion implements Step<MutationResult<Record<string, string>>> {
  readonly inputCodec = jsonCodec<MutationResult<Record<string, string>>>();
  getStepType(): string {
    return 'ReturnCloseDeletion';
  }
  execute(_context: Context, result: MutationResult<Record<string, string>>): StepDecision {
    return gracefulComplete(result.value);
  }
}

/** Delete one explicitly selected Close record. Removing a lead also removes its child records. */
export class ResourceDeletionFlow implements Flow<DeletionSelection> {
  private readonly select = new SelectDeletion();
  private readonly complete = new ReturnDeletion();
  private readonly deleteLead;
  private readonly deleteContact;
  private readonly deleteOpportunity;
  private readonly deleteTask;
  private readonly deleteNote;
  private readonly deleteCall;
  private readonly deleteEmail;
  private readonly deleteSMS;
  private readonly deleteMeeting;

  /** Bind the nine resource-specific Mutations to the named Close connection. */
  constructor(connection: Connection<Operations>) {
    this.deleteLead = newDeleteLeadStep<DeleteLeadInput>({
      stepType: 'DeleteLead',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnCloseDeletion'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Delete the requested Close Lead by ID.',
      },
    });
    this.deleteContact = newDeleteContactStep<DeleteContactInput>({
      stepType: 'DeleteContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnCloseDeletion'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Delete the requested Close Contact by ID.',
      },
    });
    this.deleteOpportunity = newDeleteOpportunityStep<DeleteOpportunityInput>({
      stepType: 'DeleteOpportunity',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnCloseDeletion'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Delete the requested Close Opportunity by ID.',
      },
    });
    this.deleteTask = newDeleteTaskStep<DeleteTaskInput>({
      stepType: 'DeleteTask',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnCloseDeletion'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Delete the requested Close Task by ID.',
      },
    });
    this.deleteNote = newDeleteNoteStep<DeleteNoteInput>({
      stepType: 'DeleteNote',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnCloseDeletion'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Delete the requested Close Note by ID.',
      },
    });
    this.deleteCall = newDeleteCallStep<DeleteCallInput>({
      stepType: 'DeleteCall',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnCloseDeletion'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Delete the requested Close Call by ID.',
      },
    });
    this.deleteEmail = newDeleteEmailStep<DeleteEmailInput>({
      stepType: 'DeleteEmail',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnCloseDeletion'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Delete the requested Close Email by ID.',
      },
    });
    this.deleteSMS = newDeleteSMSStep<DeleteSMSInput>({
      stepType: 'DeleteSMS',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnCloseDeletion'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Delete the requested Close SMS by ID.',
      },
    });
    this.deleteMeeting = newDeleteMeetingStep<DeleteMeetingInput>({
      stepType: 'DeleteMeeting',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnCloseDeletion'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Delete the requested Close Meeting by ID.',
      },
    });
  }

  /** Stable Flow identity for the Worker and Dex Web. */
  getFlowType(): string {
    return 'CloseResourceDeletionTypeScript';
  }

  /** Register each explicit resource route and the confirmation Step. */
  getSteps(): StepList<DeletionSelection> {
    return StepList.startStep(this.select).otherSteps(
      this.deleteLead,
      this.deleteContact,
      this.deleteOpportunity,
      this.deleteTask,
      this.deleteNote,
      this.deleteCall,
      this.deleteEmail,
      this.deleteSMS,
      this.deleteMeeting,
      this.complete,
    );
  }

  /** Deletion confirmations are returned as Flow results. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
