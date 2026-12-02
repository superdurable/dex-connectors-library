// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { jsonCodec, StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  newAddGuildMemberRoleStep,
  newBanGuildMemberStep,
  newCreateGuildChannelStep,
  newDeleteChannelStep,
  newDeleteMessageStep,
  newGetMessageStep,
  newKickGuildMemberStep,
  newListGuildChannelsStep,
  newListGuildMembersStep,
  newRemoveGuildMemberRoleStep,
  newTimeoutGuildMemberStep,
  newUnbanGuildMemberStep,
  newUpdateChannelStep,
  type BanGuildMemberInput,
  type Channel,
  type Connection,
  type CreateGuildChannelInput,
  type DeleteChannelInput,
  type DeleteMessageInput,
  type DeletedMessage,
  type GetMessageInput,
  type GuildChannels,
  type GuildMemberChange,
  type GuildMemberPage,
  type GuildMemberRoleInput,
  type KickGuildMemberInput,
  type ListGuildChannelsInput,
  type ListGuildMembersInput,
  type Message,
  type TimeoutGuildMemberInput,
  type UnbanGuildMemberInput,
  type UpdateChannelInput,
} from '@superdurable/connector-discord';

const ConnectionName = 'discord-announcements';


/** List one bounded page of server members. */
export class ListGuildMembersFlow implements Flow<ListGuildMembersInput> {
  private readonly completed = new ListGuildMembersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordListGuildMembersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListGuildMembersInput> {
    const operation = newListGuildMembersStep<ListGuildMembersInput>({
      stepType: 'DiscordListGuildMembers',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "List one bounded page of server members." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the listed result."
class ListGuildMembersCompleted implements Step<QueryResult<GuildMemberPage>> {
  readonly inputCodec = jsonCodec<QueryResult<GuildMemberPage>>();
  getStepType(): string { return 'DiscordListGuildMembersCompleted'; }
  execute(_context: Context, result: QueryResult<GuildMemberPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Ban one server member without deleting prior messages. */
export class BanGuildMemberFlow implements Flow<BanGuildMemberInput> {
  private readonly completed = new BanGuildMemberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordBanGuildMemberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<BanGuildMemberInput> {
    const operation = newBanGuildMemberStep<BanGuildMemberInput>({
      stepType: 'DiscordBanGuildMember',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Ban one server member without deleting prior messages." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      banned: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the banned result."
class BanGuildMemberCompleted implements Step<MutationResult<GuildMemberChange>> {
  readonly inputCodec = jsonCodec<MutationResult<GuildMemberChange>>();
  getStepType(): string { return 'DiscordBanGuildMemberCompleted'; }
  execute(_context: Context, result: MutationResult<GuildMemberChange>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one member from a server. */
export class KickGuildMemberFlow implements Flow<KickGuildMemberInput> {
  private readonly completed = new KickGuildMemberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordKickGuildMemberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<KickGuildMemberInput> {
    const operation = newKickGuildMemberStep<KickGuildMemberInput>({
      stepType: 'DiscordKickGuildMember',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Remove one member from a server." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      kicked: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the kicked result."
class KickGuildMemberCompleted implements Step<MutationResult<GuildMemberChange>> {
  readonly inputCodec = jsonCodec<MutationResult<GuildMemberChange>>();
  getStepType(): string { return 'DiscordKickGuildMemberCompleted'; }
  execute(_context: Context, result: MutationResult<GuildMemberChange>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Add one role to a server member. */
export class AddGuildMemberRoleFlow implements Flow<GuildMemberRoleInput> {
  private readonly completed = new AddGuildMemberRoleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordAddGuildMemberRoleTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GuildMemberRoleInput> {
    const operation = newAddGuildMemberRoleStep<GuildMemberRoleInput>({
      stepType: 'DiscordAddGuildMemberRole',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Add one role to a server member." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      added: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the added result."
class AddGuildMemberRoleCompleted implements Step<MutationResult<GuildMemberChange>> {
  readonly inputCodec = jsonCodec<MutationResult<GuildMemberChange>>();
  getStepType(): string { return 'DiscordAddGuildMemberRoleCompleted'; }
  execute(_context: Context, result: MutationResult<GuildMemberChange>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one role from a server member. */
export class RemoveGuildMemberRoleFlow implements Flow<GuildMemberRoleInput> {
  private readonly completed = new RemoveGuildMemberRoleCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordRemoveGuildMemberRoleTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GuildMemberRoleInput> {
    const operation = newRemoveGuildMemberRoleStep<GuildMemberRoleInput>({
      stepType: 'DiscordRemoveGuildMemberRole',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Remove one role from a server member." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      removed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the removed result."
class RemoveGuildMemberRoleCompleted implements Step<MutationResult<GuildMemberChange>> {
  readonly inputCodec = jsonCodec<MutationResult<GuildMemberChange>>();
  getStepType(): string { return 'DiscordRemoveGuildMemberRoleCompleted'; }
  execute(_context: Context, result: MutationResult<GuildMemberChange>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set one member's absolute communication timeout. */
export class TimeoutGuildMemberFlow implements Flow<TimeoutGuildMemberInput> {
  private readonly completed = new TimeoutGuildMemberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordTimeoutGuildMemberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<TimeoutGuildMemberInput> {
    const operation = newTimeoutGuildMemberStep<TimeoutGuildMemberInput>({
      stepType: 'DiscordTimeoutGuildMember',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Set one member's absolute communication timeout." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      timedOut: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the timedOut result."
class TimeoutGuildMemberCompleted implements Step<MutationResult<GuildMemberChange>> {
  readonly inputCodec = jsonCodec<MutationResult<GuildMemberChange>>();
  getStepType(): string { return 'DiscordTimeoutGuildMemberCompleted'; }
  execute(_context: Context, result: MutationResult<GuildMemberChange>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Remove one user's server ban. */
export class UnbanGuildMemberFlow implements Flow<UnbanGuildMemberInput> {
  private readonly completed = new UnbanGuildMemberCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordUnbanGuildMemberTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UnbanGuildMemberInput> {
    const operation = newUnbanGuildMemberStep<UnbanGuildMemberInput>({
      stepType: 'DiscordUnbanGuildMember',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Remove one user's server ban." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      unbanned: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the unbanned result."
class UnbanGuildMemberCompleted implements Step<MutationResult<GuildMemberChange>> {
  readonly inputCodec = jsonCodec<MutationResult<GuildMemberChange>>();
  getStepType(): string { return 'DiscordUnbanGuildMemberCompleted'; }
  execute(_context: Context, result: MutationResult<GuildMemberChange>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List visible channels in one Discord server, excluding threads. */
export class ListGuildChannelsFlow implements Flow<ListGuildChannelsInput> {
  private readonly completed = new ListGuildChannelsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordListGuildChannelsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListGuildChannelsInput> {
    const operation = newListGuildChannelsStep<ListGuildChannelsInput>({
      stepType: 'DiscordListGuildChannels',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "List visible channels in one Discord server, excluding threads." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the listed result."
class ListGuildChannelsCompleted implements Step<QueryResult<GuildChannels>> {
  readonly inputCodec = jsonCodec<QueryResult<GuildChannels>>();
  getStepType(): string { return 'DiscordListGuildChannelsCompleted'; }
  execute(_context: Context, result: QueryResult<GuildChannels>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one server text channel with bounded repeat sends. */
export class CreateGuildChannelFlow implements Flow<CreateGuildChannelInput> {
  private readonly completed = new CreateGuildChannelCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordCreateGuildChannelTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateGuildChannelInput> {
    const operation = newCreateGuildChannelStep<CreateGuildChannelInput>({
      stepType: 'DiscordCreateGuildChannel',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Create one server text channel with bounded repeat sends." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the created result."
class CreateGuildChannelCompleted implements Step<MutationResult<Channel>> {
  readonly inputCodec = jsonCodec<MutationResult<Channel>>();
  getStepType(): string { return 'DiscordCreateGuildChannelCompleted'; }
  execute(_context: Context, result: MutationResult<Channel>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the name or topic of one guild channel. */
export class UpdateChannelFlow implements Flow<UpdateChannelInput> {
  private readonly completed = new UpdateChannelCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordUpdateChannelTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateChannelInput> {
    const operation = newUpdateChannelStep<UpdateChannelInput>({
      stepType: 'DiscordUpdateChannel',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Replace the name or topic of one guild channel." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the provider result."
class UpdateChannelCompleted implements Step<MutationResult<Channel>> {
  readonly inputCodec = jsonCodec<MutationResult<Channel>>();
  getStepType(): string { return 'DiscordUpdateChannelCompleted'; }
  execute(_context: Context, result: MutationResult<Channel>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one guild channel by ID. */
export class DeleteChannelFlow implements Flow<DeleteChannelInput> {
  private readonly completed = new DeleteChannelCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordDeleteChannelTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteChannelInput> {
    const operation = newDeleteChannelStep<DeleteChannelInput>({
      stepType: 'DiscordDeleteChannel',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Delete one guild channel by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the deleted result."
class DeleteChannelCompleted implements Step<MutationResult<Channel>> {
  readonly inputCodec = jsonCodec<MutationResult<Channel>>();
  getStepType(): string { return 'DiscordDeleteChannelCompleted'; }
  execute(_context: Context, result: MutationResult<Channel>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one message in a channel by its snowflake ID. */
export class GetMessageFlow implements Flow<GetMessageInput> {
  private readonly completed = new GetMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordGetMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetMessageInput> {
    const operation = newGetMessageStep<GetMessageInput>({
      stepType: 'DiscordGetMessage',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Read one message in a channel by its snowflake ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the found result."
class GetMessageCompleted implements Step<QueryResult<Message>> {
  readonly inputCodec = jsonCodec<QueryResult<Message>>();
  getStepType(): string { return 'DiscordGetMessageCompleted'; }
  execute(_context: Context, result: QueryResult<Message>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one message the bot sent or has permission to manage. */
export class DeleteMessageFlow implements Flow<DeleteMessageInput> {
  private readonly completed = new DeleteMessageCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'DiscordDeleteMessageTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteMessageInput> {
    const operation = newDeleteMessageStep<DeleteMessageInput>({
      stepType: 'DiscordDeleteMessage',
      annotations: { groupId: 'discord', groupLabel: 'Discord',
        explanation: "Delete one message the bot sent or has permission to manage." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:discord group-label:"Discord"
// dex:explanation text:"Return the deleted result."
class DeleteMessageCompleted implements Step<MutationResult<DeletedMessage>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedMessage>>();
  getStepType(): string { return 'DiscordDeleteMessageCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedMessage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
