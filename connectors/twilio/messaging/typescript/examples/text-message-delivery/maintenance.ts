// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newDeleteMessageStep, newListMessagesStep, newRedactMessageStep, type Connection, type DeletedMessage,
  type ListMessagesInput, type Message, type MessagePage, type RedactMessageInput,
} from '@superdurable/connector-twilio-messaging';

const ConnectionName = 'twilio-messaging';

/** Return one page of message metadata from the configured account. */
export class MessageListFlow implements Flow<ListMessagesInput> {
  private readonly complete = new CompleteMessageList();
  /** Bind the message list Query to the static connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable list Flow identity. */
  getFlowType(): string { return 'TwilioMessageListTypeScript'; }
  /** Register list and completion Steps. */
  getSteps(): StepList<ListMessagesInput> {
    return StepList.startStep(newListMessagesStep<ListMessagesInput>({
      stepType: 'ListTwilioExampleMessages',
      annotations: { groupId: 'twilio-messages', groupLabel: 'Twilio Messages', explanation: 'Read a filtered page of message metadata.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.complete,
    })).otherSteps(this.complete);
  }
}

/** Redact and delete a disposable message identified by its SID. */
export class MessageMaintenanceFlow implements Flow<RedactMessageInput> {
  private readonly complete = new CompleteMessageDeletion();
  /** Bind the redaction and deletion Steps to the static connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable maintenance Flow identity. */
  getFlowType(): string { return 'TwilioMessageMaintenanceTypeScript'; }
  /** Register redaction, deletion, and completion Steps. */
  getSteps(): StepList<RedactMessageInput> {
    const remove = newDeleteMessageStep<MutationResult<Message>>({
      stepType: 'DeleteTwilioExampleMessage',
      annotations: { groupId: 'twilio-messages', groupLabel: 'Twilio Messages', explanation: 'Delete the message after confirming redaction.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: result => ({ messageSid: result.value.sid ?? '' }),
      deleted: this.complete,
    });
    return StepList.startStep(newRedactMessageStep<RedactMessageInput>({
      stepType: 'RedactTwilioExampleMessage',
      annotations: { groupId: 'twilio-messages', groupLabel: 'Twilio Messages', explanation: 'Replace the disposable message body with empty text.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: input => input,
      redacted: remove,
    })).otherSteps(remove, this.complete);
  }
}

// dex:group group-id:twilio-messages group-label:"Twilio Messages"
// dex:explanation text:"Return one page of message metadata."
class CompleteMessageList implements Step<QueryResult<MessagePage>> {
  readonly inputCodec = jsonCodec<QueryResult<MessagePage>>();
  getStepType(): string { return 'CompleteTwilioMessageList'; }
  execute(_context: Context, result: QueryResult<MessagePage>): StepDecision { return gracefulComplete(result.value); }
}

// dex:group group-id:twilio-messages group-label:"Twilio Messages"
// dex:explanation text:"Return the SID of the deleted message."
class CompleteMessageDeletion implements Step<MutationResult<DeletedMessage>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedMessage>>();
  getStepType(): string { return 'CompleteTwilioMessageDeletion'; }
  execute(_context: Context, result: MutationResult<DeletedMessage>): StepDecision { return gracefulComplete(result.value); }
}
