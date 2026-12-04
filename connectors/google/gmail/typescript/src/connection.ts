// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { ConnectionRefSchema, type ConnectionRef, type Mutation, type Query } from '@superdurable/connectors-sdk';
import type { GetMessageInput, Message, ReplyToMessageInput, SendMessageInput, SendMessageOutput, ListMessagesInput, ListThreadsInput, GetThreadInput, ListLabelsInput, GetLabelInput, MessagesPage, ThreadsPage, Thread, LabelsList, Label } from './models.js';
import { Connection as GeneratedConnection } from './generated/connection.js';

/** Operation contracts supplied by a real client or scripted mock. */
export interface GmailOperations {
  /** Bind the listMessages Query when supported. */ listMessages?(): Query<ListMessagesInput, MessagesPage>;
  /** Bind the listThreads Query when supported. */ listThreads?(): Query<ListThreadsInput, ThreadsPage>;
  /** Bind the getThread Query when supported. */ getThread?(): Query<GetThreadInput, Thread>;
  /** Bind the listLabels Query when supported. */ listLabels?(): Query<ListLabelsInput, LabelsList>;
  /** Bind the getLabel Query when supported. */ getLabel?(): Query<GetLabelInput, Label>;
  /** Read one message. */ getMessage(): Query<GetMessageInput, Message>;
  /** Send a new message. */ sendMessage(): Mutation<SendMessageInput, SendMessageOutput>;
  /** Reply in an existing thread. */ replyToMessage(): Mutation<ReplyToMessageInput, SendMessageOutput>;
}

/** Named Gmail connection passed to operation Step factories. */
export class GmailConnection extends GeneratedConnection<Required<GmailOperations>> {
  /** Operation implementations constrained by Gmail's public input and output contracts. */
  declare readonly operations: Required<GmailOperations>;
  /** Bind operation implementations to a static named Google connection. */
  constructor(operations: GmailOperations, reference: ConnectionRef) {
    if (!operations) throw new TypeError('Gmail connector operations are required');
    const validatedReference = ConnectionRefSchema.parse(reference);
    if (validatedReference.provider !== 'google') throw new TypeError('Gmail connection provider must be google');
    super(validatedReference, hasMailboxQueries(operations) ? operations : {
      listMessages: requiredQuery(operations.listMessages?.bind(operations)),
      listThreads: requiredQuery(operations.listThreads?.bind(operations)),
      getThread: requiredQuery(operations.getThread?.bind(operations)),
      listLabels: requiredQuery(operations.listLabels?.bind(operations)),
      getLabel: requiredQuery(operations.getLabel?.bind(operations)),
      getMessage: operations.getMessage.bind(operations),
      sendMessage: operations.sendMessage.bind(operations),
      replyToMessage: operations.replyToMessage.bind(operations),
    });
  }
}


function hasMailboxQueries(operations: GmailOperations): operations is Required<GmailOperations> {
  return !!operations.listMessages && !!operations.listThreads && !!operations.getThread &&
    !!operations.listLabels && !!operations.getLabel;
}

function requiredQuery<Input, Output>(query: (() => Query<Input, Output>) | undefined): () => Query<Input, Output> {
  return query ?? (() => { throw new TypeError('Gmail custom connection did not bind this mailbox operation'); });
}
