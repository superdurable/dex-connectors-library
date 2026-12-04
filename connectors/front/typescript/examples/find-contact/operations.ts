// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newGetContactStep,
  type GetContactInput,
  type Contact,
  newListContactsStep,
  type ListContactsInput,
  type ContactsPage,
  newListInboxesStep,
  type ListInboxesInput,
  type DirectoryPage,
  newListTagsStep,
  type ListTagsInput,
  newListTeammatesStep,
  type ListTeammatesInput,
  newGetMessageStep,
  type GetMessageInput,
  type Message,
  newListConversationMessagesStep,
  type ListConversationMessagesInput,
  type MessagesPage,
  newListConversationCommentsStep,
  type ListConversationCommentsInput,
  type CommentsPage,
  newSendNewMessageStep,
  type SendNewMessageInput,
  type SentMessage,
} from '@superdurable/connector-front';

const ConnectionName = 'front-support';


/** Read one Front contact by its contact ID. */
export class GetContactFlow implements Flow<GetContactInput> {
  private readonly completed = new GetContactCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FrontGetContactTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetContactInput> {
    const operation = newGetContactStep<GetContactInput>({
      stepType: 'FrontGetContact',
      annotations: { groupId: 'front', groupLabel: 'Front',
        explanation: 'Read one Front contact by its contact ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:front group-label:"Front"
// dex:explanation text:"Return the found result."
class GetContactCompleted implements Step<QueryResult<Contact>> {
  readonly inputCodec = jsonCodec<QueryResult<Contact>>();
  getStepType(): string { return 'FrontGetContactCompleted'; }
  execute(_context: Context, result: QueryResult<Contact>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of Front contacts. */
export class ListContactsFlow implements Flow<ListContactsInput> {
  private readonly completed = new ListContactsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FrontListContactsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListContactsInput> {
    const operation = newListContactsStep<ListContactsInput>({
      stepType: 'FrontListContacts',
      annotations: { groupId: 'front', groupLabel: 'Front',
        explanation: 'List one bounded page of Front contacts.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:front group-label:"Front"
// dex:explanation text:"Return the listed result."
class ListContactsCompleted implements Step<QueryResult<ContactsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ContactsPage>>();
  getStepType(): string { return 'FrontListContactsCompleted'; }
  execute(_context: Context, result: QueryResult<ContactsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List the Front inboxes visible to the connection. */
export class ListInboxesFlow implements Flow<ListInboxesInput> {
  private readonly completed = new ListInboxesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FrontListInboxesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListInboxesInput> {
    const operation = newListInboxesStep<ListInboxesInput>({
      stepType: 'FrontListInboxes',
      annotations: { groupId: 'front', groupLabel: 'Front',
        explanation: 'List the Front inboxes visible to the connection.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:front group-label:"Front"
// dex:explanation text:"Return the listed result."
class ListInboxesCompleted implements Step<QueryResult<DirectoryPage>> {
  readonly inputCodec = jsonCodec<QueryResult<DirectoryPage>>();
  getStepType(): string { return 'FrontListInboxesCompleted'; }
  execute(_context: Context, result: QueryResult<DirectoryPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of Front tags. */
export class ListTagsFlow implements Flow<ListTagsInput> {
  private readonly completed = new ListTagsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FrontListTagsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTagsInput> {
    const operation = newListTagsStep<ListTagsInput>({
      stepType: 'FrontListTags',
      annotations: { groupId: 'front', groupLabel: 'Front',
        explanation: 'List one bounded page of Front tags.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:front group-label:"Front"
// dex:explanation text:"Return the listed result."
class ListTagsCompleted implements Step<QueryResult<DirectoryPage>> {
  readonly inputCodec = jsonCodec<QueryResult<DirectoryPage>>();
  getStepType(): string { return 'FrontListTagsCompleted'; }
  execute(_context: Context, result: QueryResult<DirectoryPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List the Front teammates visible to the connection. */
export class ListTeammatesFlow implements Flow<ListTeammatesInput> {
  private readonly completed = new ListTeammatesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FrontListTeammatesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListTeammatesInput> {
    const operation = newListTeammatesStep<ListTeammatesInput>({
      stepType: 'FrontListTeammates',
      annotations: { groupId: 'front', groupLabel: 'Front',
        explanation: 'List the Front teammates visible to the connection.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:front group-label:"Front"
// dex:explanation text:"Return the listed result."
class ListTeammatesCompleted implements Step<QueryResult<DirectoryPage>> {
  readonly inputCodec = jsonCodec<QueryResult<DirectoryPage>>();
  getStepType(): string { return 'FrontListTeammatesCompleted'; }
  execute(_context: Context, result: QueryResult<DirectoryPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one Front message by its message ID. */
export class GetMessageFlow implements Flow<GetMessageInput> {
  private readonly completed = new GetMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FrontGetMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetMessageInput> {
    const operation = newGetMessageStep<GetMessageInput>({
      stepType: 'FrontGetMessage',
      annotations: { groupId: 'front', groupLabel: 'Front',
        explanation: 'Read one Front message by its message ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:front group-label:"Front"
// dex:explanation text:"Return the found result."
class GetMessageCompleted implements Step<QueryResult<Message>> {
  readonly inputCodec = jsonCodec<QueryResult<Message>>();
  getStepType(): string { return 'FrontGetMessageCompleted'; }
  execute(_context: Context, result: QueryResult<Message>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List one bounded page of messages in a Front conversation. */
export class ListConversationMessagesFlow implements Flow<ListConversationMessagesInput> {
  private readonly completed = new ListConversationMessagesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FrontListConversationMessagesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListConversationMessagesInput> {
    const operation = newListConversationMessagesStep<ListConversationMessagesInput>({
      stepType: 'FrontListConversationMessages',
      annotations: { groupId: 'front', groupLabel: 'Front',
        explanation: 'List one bounded page of messages in a Front conversation.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:front group-label:"Front"
// dex:explanation text:"Return the listed result."
class ListConversationMessagesCompleted implements Step<QueryResult<MessagesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<MessagesPage>>();
  getStepType(): string { return 'FrontListConversationMessagesCompleted'; }
  execute(_context: Context, result: QueryResult<MessagesPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List internal comments in a Front conversation. */
export class ListConversationCommentsFlow implements Flow<ListConversationCommentsInput> {
  private readonly completed = new ListConversationCommentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FrontListConversationCommentsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListConversationCommentsInput> {
    const operation = newListConversationCommentsStep<ListConversationCommentsInput>({
      stepType: 'FrontListConversationComments',
      annotations: { groupId: 'front', groupLabel: 'Front',
        explanation: 'List internal comments in a Front conversation.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:front group-label:"Front"
// dex:explanation text:"Return the listed result."
class ListConversationCommentsCompleted implements Step<QueryResult<CommentsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<CommentsPage>>();
  getStepType(): string { return 'FrontListConversationCommentsCompleted'; }
  execute(_context: Context, result: QueryResult<CommentsPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Send a message that starts a Front conversation. */
export class SendNewMessageFlow implements Flow<SendNewMessageInput> {
  private readonly completed = new SendNewMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'FrontSendNewMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendNewMessageInput> {
    const operation = newSendNewMessageStep<SendNewMessageInput>({
      stepType: 'FrontSendNewMessage',
      annotations: { groupId: 'front', groupLabel: 'Front',
        explanation: 'Send a message that starts a Front conversation.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:front group-label:"Front"
// dex:explanation text:"Return the sent result."
class SendNewMessageCompleted implements Step<MutationResult<SentMessage>> {
  readonly inputCodec = jsonCodec<MutationResult<SentMessage>>();
  getStepType(): string { return 'FrontSendNewMessageCompleted'; }
  execute(_context: Context, result: MutationResult<SentMessage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
