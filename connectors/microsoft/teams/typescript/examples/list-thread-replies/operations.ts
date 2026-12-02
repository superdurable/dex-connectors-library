// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newListChannelsStep,
  type ListChannelsInput,
  type ListChannelsOutput,
  newGetChannelStep,
  type GetChannelInput,
  type Channel,
  newListChannelMessagesStep,
  type ListChannelMessagesInput,
  type ListChannelMessagesOutput,
  newGetChannelMessageStep,
  type GetChannelMessageInput,
  type Message,
  newListChatsStep,
  type ListChatsInput,
  type ListChatsOutput,
  newGetChatStep,
  type GetChatInput,
  type Chat,
} from '@superdurable/connector-microsoft-teams';

const ConnectionName = 'microsoft-teams-incident';


/** Read the visible channels of a team. */
export class ListChannelsFlow implements Flow<ListChannelsInput> {
  private readonly completed = new ListChannelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamsListChannelsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListChannelsInput> {
    const operation = newListChannelsStep<ListChannelsInput>({
      stepType: 'TeamsListChannels',
      annotations: { groupId: 'microsoft-teams', groupLabel: 'Teams',
        explanation: 'Read the visible channels of a team.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-teams group-label:"Teams"
// dex:explanation text:"Return the listed result."
class ListChannelsCompleted implements Step<QueryResult<ListChannelsOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<ListChannelsOutput>>();
  getStepType(): string { return 'TeamsListChannelsCompleted'; }
  execute(_context: Context, result: QueryResult<ListChannelsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read channel metadata by Graph ID. */
export class GetChannelFlow implements Flow<GetChannelInput> {
  private readonly completed = new GetChannelCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamsGetChannelTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetChannelInput> {
    const operation = newGetChannelStep<GetChannelInput>({
      stepType: 'TeamsGetChannel',
      annotations: { groupId: 'microsoft-teams', groupLabel: 'Teams',
        explanation: 'Read channel metadata by Graph ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-teams group-label:"Teams"
// dex:explanation text:"Return the found result."
class GetChannelCompleted implements Step<QueryResult<Channel>> {
  readonly inputCodec = jsonCodec<QueryResult<Channel>>();
  getStepType(): string { return 'TeamsGetChannelCompleted'; }
  execute(_context: Context, result: QueryResult<Channel>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a page of root channel messages. */
export class ListChannelMessagesFlow implements Flow<ListChannelMessagesInput> {
  private readonly completed = new ListChannelMessagesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamsListChannelMessagesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListChannelMessagesInput> {
    const operation = newListChannelMessagesStep<ListChannelMessagesInput>({
      stepType: 'TeamsListChannelMessages',
      annotations: { groupId: 'microsoft-teams', groupLabel: 'Teams',
        explanation: 'Read a page of root channel messages.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-teams group-label:"Teams"
// dex:explanation text:"Return the listed result."
class ListChannelMessagesCompleted implements Step<QueryResult<ListChannelMessagesOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<ListChannelMessagesOutput>>();
  getStepType(): string { return 'TeamsListChannelMessagesCompleted'; }
  execute(_context: Context, result: QueryResult<ListChannelMessagesOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a root channel message by ID. */
export class GetChannelMessageFlow implements Flow<GetChannelMessageInput> {
  private readonly completed = new GetChannelMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamsGetChannelMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetChannelMessageInput> {
    const operation = newGetChannelMessageStep<GetChannelMessageInput>({
      stepType: 'TeamsGetChannelMessage',
      annotations: { groupId: 'microsoft-teams', groupLabel: 'Teams',
        explanation: 'Read a root channel message by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-teams group-label:"Teams"
// dex:explanation text:"Return the found result."
class GetChannelMessageCompleted implements Step<QueryResult<Message>> {
  readonly inputCodec = jsonCodec<QueryResult<Message>>();
  getStepType(): string { return 'TeamsGetChannelMessageCompleted'; }
  execute(_context: Context, result: QueryResult<Message>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read chat metadata for the signed-in user. */
export class ListChatsFlow implements Flow<ListChatsInput> {
  private readonly completed = new ListChatsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamsListChatsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListChatsInput> {
    const operation = newListChatsStep<ListChatsInput>({
      stepType: 'TeamsListChats',
      annotations: { groupId: 'microsoft-teams', groupLabel: 'Teams',
        explanation: 'Read chat metadata for the signed-in user.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-teams group-label:"Teams"
// dex:explanation text:"Return the listed result."
class ListChatsCompleted implements Step<QueryResult<ListChatsOutput>> {
  readonly inputCodec = jsonCodec<QueryResult<ListChatsOutput>>();
  getStepType(): string { return 'TeamsListChatsCompleted'; }
  execute(_context: Context, result: QueryResult<ListChatsOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read chat metadata by Graph ID. */
export class GetChatFlow implements Flow<GetChatInput> {
  private readonly completed = new GetChatCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'TeamsGetChatTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetChatInput> {
    const operation = newGetChatStep<GetChatInput>({
      stepType: 'TeamsGetChat',
      annotations: { groupId: 'microsoft-teams', groupLabel: 'Teams',
        explanation: 'Read chat metadata by Graph ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:microsoft-teams group-label:"Teams"
// dex:explanation text:"Return the found result."
class GetChatCompleted implements Step<QueryResult<Chat>> {
  readonly inputCodec = jsonCodec<QueryResult<Chat>>();
  getStepType(): string { return 'TeamsGetChatCompleted'; }
  execute(_context: Context, result: QueryResult<Chat>): StepDecision {
    return gracefulComplete(result.value);
  }
}
