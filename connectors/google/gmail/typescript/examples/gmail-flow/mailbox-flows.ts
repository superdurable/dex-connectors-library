// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type GmailConnection,
  newListMessagesStep, type ListMessagesInput, type MessagesPage,
  newListThreadsStep, type ListThreadsInput, type ThreadsPage,
  newGetThreadStep, type GetThreadInput, type Thread,
  newListLabelsStep, type ListLabelsInput, type LabelsList,
  newGetLabelStep, type GetLabelInput, type Label,
} from '@superdurable/connector-google-gmail';

const ConnectionName = 'gmail-inbox';


/** Return matching message and thread IDs. */
export class MailboxMessageSearchFlow implements Flow<ListMessagesInput> {
  private readonly complete = new CompleteMailboxMessageSearch();

  /** Keep the static connection outside Flow state. */
  constructor(private readonly connection: GmailConnection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'GmailMailboxMessageSearch'; }
  /** Register the query and completion Steps. */
  getSteps(): StepList<ListMessagesInput> {
    const query = newListMessagesStep<ListMessagesInput>({
      stepType: 'GmailMailboxMessageSearchRequest',
      annotations: { groupId: 'gmail-mailbox', groupLabel: 'Gmail mailbox', explanation: 'Return matching message and thread IDs.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(query).otherSteps(this.complete);
  }
}

// dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
// dex:explanation text:"Return matching message and thread IDs."
class CompleteMailboxMessageSearch implements Step<QueryResult<MessagesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<MessagesPage>>();
  getStepType(): string { return 'CompleteGmailMailboxMessageSearch'; }
  execute(_context: Context, result: QueryResult<MessagesPage>): StepDecision { return gracefulComplete(result.value); }
}


/** Return matching conversation IDs and snippets. */
export class MailboxThreadSearchFlow implements Flow<ListThreadsInput> {
  private readonly complete = new CompleteMailboxThreadSearch();

  /** Keep the static connection outside Flow state. */
  constructor(private readonly connection: GmailConnection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'GmailMailboxThreadSearch'; }
  /** Register the query and completion Steps. */
  getSteps(): StepList<ListThreadsInput> {
    const query = newListThreadsStep<ListThreadsInput>({
      stepType: 'GmailMailboxThreadSearchRequest',
      annotations: { groupId: 'gmail-mailbox', groupLabel: 'Gmail mailbox', explanation: 'Return matching conversation IDs and snippets.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(query).otherSteps(this.complete);
  }
}

// dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
// dex:explanation text:"Return matching conversation IDs and snippets."
class CompleteMailboxThreadSearch implements Step<QueryResult<ThreadsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ThreadsPage>>();
  getStepType(): string { return 'CompleteGmailMailboxThreadSearch'; }
  execute(_context: Context, result: QueryResult<ThreadsPage>): StepDecision { return gracefulComplete(result.value); }
}


/** Decode the messages in one Gmail conversation. */
export class MailboxThreadReadFlow implements Flow<GetThreadInput> {
  private readonly complete = new CompleteMailboxThreadRead();

  /** Keep the static connection outside Flow state. */
  constructor(private readonly connection: GmailConnection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'GmailMailboxThreadRead'; }
  /** Register the query and completion Steps. */
  getSteps(): StepList<GetThreadInput> {
    const query = newGetThreadStep<GetThreadInput>({
      stepType: 'GmailMailboxThreadReadRequest',
      annotations: { groupId: 'gmail-mailbox', groupLabel: 'Gmail mailbox', explanation: 'Decode the messages in one Gmail conversation.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(query).otherSteps(this.complete);
  }
}

// dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
// dex:explanation text:"Decode the messages in one Gmail conversation."
class CompleteMailboxThreadRead implements Step<QueryResult<Thread>> {
  readonly inputCodec = jsonCodec<QueryResult<Thread>>();
  getStepType(): string { return 'CompleteGmailMailboxThreadRead'; }
  execute(_context: Context, result: QueryResult<Thread>): StepDecision { return gracefulComplete(result.value); }
}


/** Return the labels visible in the mailbox. */
export class MailboxLabelListFlow implements Flow<ListLabelsInput> {
  private readonly complete = new CompleteMailboxLabelList();

  /** Keep the static connection outside Flow state. */
  constructor(private readonly connection: GmailConnection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'GmailMailboxLabelList'; }
  /** Register the query and completion Steps. */
  getSteps(): StepList<ListLabelsInput> {
    const query = newListLabelsStep<ListLabelsInput>({
      stepType: 'GmailMailboxLabelListRequest',
      annotations: { groupId: 'gmail-mailbox', groupLabel: 'Gmail mailbox', explanation: 'Return the labels visible in the mailbox.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    });
    return StepList.startStep(query).otherSteps(this.complete);
  }
}

// dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
// dex:explanation text:"Return the labels visible in the mailbox."
class CompleteMailboxLabelList implements Step<QueryResult<LabelsList>> {
  readonly inputCodec = jsonCodec<QueryResult<LabelsList>>();
  getStepType(): string { return 'CompleteGmailMailboxLabelList'; }
  execute(_context: Context, result: QueryResult<LabelsList>): StepDecision { return gracefulComplete(result.value); }
}


/** Return one label and its message and thread counts. */
export class MailboxLabelReadFlow implements Flow<GetLabelInput> {
  private readonly complete = new CompleteMailboxLabelRead();

  /** Keep the static connection outside Flow state. */
  constructor(private readonly connection: GmailConnection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'GmailMailboxLabelRead'; }
  /** Register the query and completion Steps. */
  getSteps(): StepList<GetLabelInput> {
    const query = newGetLabelStep<GetLabelInput>({
      stepType: 'GmailMailboxLabelReadRequest',
      annotations: { groupId: 'gmail-mailbox', groupLabel: 'Gmail mailbox', explanation: 'Return one label and its message and thread counts.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.complete,
    });
    return StepList.startStep(query).otherSteps(this.complete);
  }
}

// dex:group group-id:gmail-mailbox group-label:"Gmail mailbox"
// dex:explanation text:"Return one label and its message and thread counts."
class CompleteMailboxLabelRead implements Step<QueryResult<Label>> {
  readonly inputCodec = jsonCodec<QueryResult<Label>>();
  getStepType(): string { return 'CompleteGmailMailboxLabelRead'; }
  execute(_context: Context, result: QueryResult<Label>): StepDecision { return gracefulComplete(result.value); }
}
