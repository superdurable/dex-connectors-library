// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import type { DiscordClient, FencedExchange } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';
import { decodeChannel, decodeMessage, decodeObject, decodeTime, mutationOutcome, queryOutcome, trimGoWhitespace } from './operations.js';

type Document = Record<string, unknown>;
type Decode<Output> = (body: Uint8Array) => Output;
const zeroChannel: models.Channel = { id: '', type: 0 };
const zeroMember: models.GuildMemberChange = { guildId: '', userId: '' };
const zeroMessage: models.Message = {
  id: '', channelId: '', author: { id: '', username: '', isBot: false }, content: '', timestamp: '0001-01-01T00:00:00Z', type: 0,
};
const refusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);

abstract class DiscordQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated Discord client. */
  constructor(protected readonly client: DiscordClient) {}
  /** Return the generated operation contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class DiscordMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated Discord client. */
  constructor(protected readonly client: DiscordClient) {}
  /** Return the generated operation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the stable Call ID as the logical write key. */
  idempotencyKey(callID: string): string { return callID; }
}

/** Read a bounded page of server members. */
export class ListGuildMembersOperation extends DiscordQuery implements Query<models.ListGuildMembersInput, models.GuildMemberPage> {
  protected readonly contract = definitions.ListGuildMembersDefinition;
  /** Return member summaries and a cursor when the page is full. */
  async invoke(call: Call, input: models.ListGuildMembersInput): Promise<QueryAttempt<models.GuildMemberPage>> {
    const empty: models.GuildMemberPage = { members: [] }, limit = input.limit || 100;
    if (!isID(input.guildId) || !Number.isInteger(limit) || limit < 1 || limit > 1000 ||
        (input.afterUserId && !isID(input.afterUserId))) return queryDefect(call, empty);
    const after = input.afterUserId ? '&after=' + input.afterUserId : '';
    const path = `/guilds/${input.guildId}/members?limit=${limit}${after}`;
    return read(this.client, call, path, input.guildId, empty, 'listed', body => memberPage(body, limit));
  }
}

/** Ban one user without deleting previous messages. */
export class BanGuildMemberOperation extends DiscordMutation implements Mutation<models.BanGuildMemberInput, models.GuildMemberChange> {
  protected readonly contract = definitions.BanGuildMemberDefinition;
  /** Confirm the ban for the specified user. */
  invoke(call: Call, input: models.BanGuildMemberInput): Promise<MutationAttempt<models.GuildMemberChange>> {
    const { guildId, userId } = input;
    return memberAction(this.client, call, 'PUT', `/guilds/${guildId}/bans/${userId}`, 'banned', { guildId, userId });
  }
}

/** Remove one member from a server. */
export class KickGuildMemberOperation extends DiscordMutation implements Mutation<models.KickGuildMemberInput, models.GuildMemberChange> {
  protected readonly contract = definitions.KickGuildMemberDefinition;
  /** Return the removed member identity. */
  invoke(call: Call, input: models.KickGuildMemberInput): Promise<MutationAttempt<models.GuildMemberChange>> {
    const { guildId, userId } = input;
    return memberAction(this.client, call, 'DELETE', memberPath(guildId, userId), 'kicked', { guildId, userId });
  }
}

/** Add one role to a server member. */
export class AddGuildMemberRoleOperation extends DiscordMutation implements Mutation<models.GuildMemberRoleInput, models.GuildMemberChange> {
  protected readonly contract = definitions.AddGuildMemberRoleDefinition;
  /** Return the changed membership and role identities. */
  invoke(call: Call, input: models.GuildMemberRoleInput): Promise<MutationAttempt<models.GuildMemberChange>> {
    return roleAction(this.client, call, input, 'PUT', 'added');
  }
}

/** Remove one role from a server member. */
export class RemoveGuildMemberRoleOperation extends DiscordMutation implements Mutation<models.GuildMemberRoleInput, models.GuildMemberChange> {
  protected readonly contract = definitions.RemoveGuildMemberRoleDefinition;
  /** Return the changed membership and role identities. */
  invoke(call: Call, input: models.GuildMemberRoleInput): Promise<MutationAttempt<models.GuildMemberChange>> {
    return roleAction(this.client, call, input, 'DELETE', 'removed');
  }
}

/** Set an absolute member communication timeout. */
export class TimeoutGuildMemberOperation extends DiscordMutation implements Mutation<models.TimeoutGuildMemberInput, models.GuildMemberChange> {
  protected readonly contract = definitions.TimeoutGuildMemberDefinition;
  /** Require Discord to confirm the requested timeout instant. */
  async invoke(call: Call, input: models.TimeoutGuildMemberInput): Promise<MutationAttempt<models.GuildMemberChange>> {
    try { timeoutInstant(input.timeoutUntil); } catch { return mutationDefect(call, zeroMember); }
    const { guildId, userId, timeoutUntil } = input;
    return memberAction(this.client, call, 'PATCH', memberPath(guildId, userId), 'timedOut', { guildId, userId, timeoutUntil },
      { communication_disabled_until: timeoutUntil });
  }
}

/** Remove one user's server ban. */
export class UnbanGuildMemberOperation extends DiscordMutation implements Mutation<models.UnbanGuildMemberInput, models.GuildMemberChange> {
  protected readonly contract = definitions.UnbanGuildMemberDefinition;
  /** Return the unbanned user identity. */
  invoke(call: Call, input: models.UnbanGuildMemberInput): Promise<MutationAttempt<models.GuildMemberChange>> {
    const { guildId, userId } = input;
    return memberAction(this.client, call, 'DELETE', `/guilds/${guildId}/bans/${userId}`, 'unbanned', { guildId, userId });
  }
}

/** Read the visible channels in one server. */
export class ListGuildChannelsOperation extends DiscordQuery implements Query<models.ListGuildChannelsInput, models.GuildChannels> {
  protected readonly contract = definitions.ListGuildChannelsDefinition;
  /** Return channels with the requested server identity. */
  async invoke(call: Call, input: models.ListGuildChannelsInput): Promise<QueryAttempt<models.GuildChannels>> {
    const empty: models.GuildChannels = { channels: [] };
    if (!isID(input.guildId)) return queryDefect(call, empty);
    return read(this.client, call, `/guilds/${input.guildId}/channels`, input.guildId, empty, 'listed', body => {
      const channels = array(body).map(item => {
        const channel = decodeChannel(object(item));
        if (channel.guildId && channel.guildId !== input.guildId) throw new TypeError('foreign channel');
        return { ...channel, guildId: input.guildId };
      });
      return { channels };
    });
  }
}

/** Replace the name or topic on one channel. */
export class UpdateChannelOperation extends DiscordMutation implements Mutation<models.UpdateChannelInput, models.Channel> {
  protected readonly contract = definitions.UpdateChannelDefinition;
  /** Accept an empty topic and verify the returned update. */
  async invoke(call: Call, input: models.UpdateChannelInput): Promise<MutationAttempt<models.Channel>> {
    const { channelId, name, topic } = input;
    if (!isID(channelId) || (name == null && topic == null) || (name != null && !validName(name)) ||
      (topic != null && !validUnicode(topic, 1024))) return mutationDefect(call, zeroChannel);
    const payload = { ...(name != null ? { name } : {}), ...(topic != null ? { topic } : {}) };
    return channelWrite(this.client, call, channelId, 'PATCH', 'updated', body => {
      const value = decodeChannel(decodeObject(body), channelId);
      if ((name != null && (value.name ?? '') !== name) || (topic != null && (value.topic ?? '') !== topic))
        throw new TypeError('different channel update');
      return value;
    }, payload);
  }
}

/** Delete one channel by ID. */
export class DeleteChannelOperation extends DiscordMutation implements Mutation<models.DeleteChannelInput, models.Channel> {
  protected readonly contract = definitions.DeleteChannelDefinition;
  /** Return the channel confirmed by Discord. */
  async invoke(call: Call, input: models.DeleteChannelInput): Promise<MutationAttempt<models.Channel>> {
    if (!isID(input.channelId)) return mutationDefect(call, zeroChannel);
    return channelWrite(this.client, call, input.channelId, 'DELETE', 'deleted', body => decodeChannel(decodeObject(body), input.channelId));
  }
}

/** Read one message by channel and ID. */
export class GetMessageOperation extends DiscordQuery implements Query<models.GetMessageInput, models.Message> {
  protected readonly contract = definitions.GetMessageDefinition;
  /** Return the message matching both requested IDs. */
  async invoke(call: Call, input: models.GetMessageInput): Promise<QueryAttempt<models.Message>> {
    if (!isID(input.channelId) || !isID(input.messageId)) return queryDefect(call, zeroMessage);
    return read(this.client, call, messagePath(input.channelId, input.messageId), input.messageId, zeroMessage, 'found', body => {
      const value = decodeMessage(decodeObject(body), input.channelId);
      if (value.id !== input.messageId) throw new TypeError('different message');
      return value;
    });
  }
}

/** Delete one message in a channel. */
export class DeleteMessageOperation extends DiscordMutation implements Mutation<models.DeleteMessageInput, models.DeletedMessage> {
  protected readonly contract = definitions.DeleteMessageDefinition;
  /** Return the channel and message IDs after the deletion. */
  async invoke(call: Call, input: models.DeleteMessageInput): Promise<MutationAttempt<models.DeletedMessage>> {
    const empty = { channelId: '', messageId: '' };
    if (!isID(input.channelId) || !isID(input.messageId)) return mutationDefect(call, empty);
    const result = await this.client.exchange(call, call.operation.operationId, 'DELETE', messagePath(input.channelId, input.messageId), input.messageId);
    if ('outcome' in result) return mutationOutcome(result.outcome, empty);
    return newMutationBranch('deleted', { channelId: input.channelId, messageId: input.messageId }, this.client.receipt(call, input.messageId));
  }
}

/** Create a server text channel with bounded resends. */
export class CreateGuildChannelOperation extends DiscordMutation implements Mutation<models.CreateGuildChannelInput, models.Channel> {
  protected readonly contract = definitions.CreateGuildChannelDefinition;
  /** Read back a checkpointed channel ID before considering another send. */
  async invoke(call: Call, input: models.CreateGuildChannelInput): Promise<MutationAttempt<models.Channel>> {
    const topic = input.topic ?? '';
    if (!isID(input.guildId) || !validName(input.name) || !validUnicode(topic, 1024)) return mutationDefect(call, zeroChannel);
    const defaultMaxSends = definitionMaxSends(this.contract);
    const maxSends = call.maxSendsOverride ?? defaultMaxSends;
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends: defaultMaxSends }); }
    catch { return mutationDefect(call, zeroChannel); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return retry(call, 'AVAILABILITY');
    if (decision.marker?.providerId) return readCreatedChannel(this.client, call, input, decision.marker.providerId);
    if (decision.kind === 'readBackRequired') return uncertain(call);
    const prior = decision.priorSendUpperBound ?? 0;
    const credential = await this.client.resolveBotToken(call, call.operation.operationId);
    if ('outcome' in credential) {
      if (prior) return retry(call, 'AVAILABILITY');
      if (decision.kind === 'sendAllowed') {
        try { await fence.recordNotSent(); } catch { /* No provider request was made. */ }
      }
      return newMutationBranch('defect', zeroChannel, {}, credential.outcome.failure);
    }
    const body = Buffer.from(JSON.stringify({ name: input.name, type: 0, ...(topic ? { topic } : {}) }));
    const path = `/guilds/${input.guildId}/channels`;
    let exchange: FencedExchange;
    try { exchange = await fence.dispatch(signal => this.client.sendFenced(path, credential.token, body, signal)); }
    catch { return retry(call, 'AVAILABILITY'); }
    return createdChannel(this.client, call, input, fence, prior, maxSends, exchange);
  }
}

async function createdChannel(
  client: DiscordClient, call: Call, input: models.CreateGuildChannelInput, fence: ReturnType<typeof newFence>,
  prior: number, maxSends: number, exchange: FencedExchange,
): Promise<MutationAttempt<models.Channel>> {
  const { status } = exchange;
  const success = status >= 200 && status < 300;
  const canResend = prior + 1 < maxSends;
  if (exchange.error && (exchange.error !== 'tooLarge' || success)) return unknownOutcome(call, canResend);
  const operation = call.operation.operationId;
  if (status === 429 || status === 503) {
    try { await fence.recordCanResend(); } catch { /* Discord explicitly refused this send. */ }
    const outcome = client.classifyErrorResponse(operation, exchange, {});
    return newMutationRetry(outcome.failure, outcome.retryAfterMs);
  }
  if (status === 408 || status >= 500)
    return unknownOutcome(call, canResend, client.classifyErrorResponse(operation, exchange, {}).retryAfterMs);
  if (!success) {
    if (prior || !definiteCreationRefusal(exchange)) return unknownOutcome(call, canResend);
    try { await fence.recordCanResend(); } catch { return retry(call, 'AVAILABILITY'); }
    const receipt = client.receipt(call, input.guildId);
    return newMutationBranch('providerRejected', zeroChannel, receipt, client.classifyErrorResponse(operation, exchange, receipt).failure);
  }
  let fields: Document, id: string;
  try {
    fields = decodeObject(exchange.body);
    id = optionalText(fields, 'id');
    for (const key of ['guild_id', 'name', 'topic', 'last_message_id']) optionalText(fields, key);
    if (fields.type != null && !Number.isInteger(fields.type)) throw new TypeError('invalid channel type');
  } catch { return unknownOutcome(call, canResend); }
  if (!isID(id)) return unknownOutcome(call, canResend);
  try { await fence.recordProviderId(id); } catch { /* The returned ID still permits read-back. */ }
  try {
    const value = decodeChannel(fields, id);
    if (matchesCreated(value, input)) return newMutationBranch('created', value, client.receipt(call, id));
  } catch { /* A partial response can be confirmed by ID. */ }
  return readCreatedChannel(client, call, input, id);
}

async function readCreatedChannel(client: DiscordClient, call: Call, input: models.CreateGuildChannelInput, id: string): Promise<MutationAttempt<models.Channel>> {
  if (!isID(id)) return uncertain(call);
  const result = await client.exchange(call, call.operation.operationId, 'GET', `/channels/${id}`, id);
  if ('outcome' in result) {
    return result.outcome.disposition === 'retry' ? newMutationRetry(result.outcome.failure, result.outcome.retryAfterMs) : uncertain(call);
  }
  try {
    const value = decodeChannel(decodeObject(result.response.body), id);
    if (matchesCreated(value, input)) return newMutationBranch('created', value, client.receipt(call, id));
  } catch { /* This result cannot confirm the earlier write. */ }
  return uncertain(call);
}

function matchesCreated(value: models.Channel, input: models.CreateGuildChannelInput): boolean {
  return value.guildId === input.guildId && value.name === input.name && value.type === 0;
}

function roleAction(
  client: DiscordClient, call: Call, input: models.GuildMemberRoleInput, method: string, success: string,
): Promise<MutationAttempt<models.GuildMemberChange>> {
  const { guildId, userId, roleId } = input;
  return memberAction(client, call, method, memberPath(guildId, userId) + '/roles/' + roleId, success,
    { guildId, userId, ...(roleId ? { roleId } : {}) });
}

async function memberAction(client: DiscordClient, call: Call, method: string, path: string, success: string,
  change: models.GuildMemberChange, payload?: Document): Promise<MutationAttempt<models.GuildMemberChange>> {
  if (!isID(change.guildId) || !isID(change.userId) || (change.roleId && !isID(change.roleId)))
    return mutationDefect(call, zeroMember);
  const result = await client.exchange(call, call.operation.operationId, method, path, change.userId, payload);
  if ('outcome' in result) return mutationOutcome(result.outcome, zeroMember);
  if (change.timeoutUntil) {
    try {
      const value = decodeObject(result.response.body);
      const id = optionalText(object(value.user ?? {}), 'id');
      if ((id && id !== change.userId) || timeoutInstant(optionalText(value, 'communication_disabled_until')) !== timeoutInstant(change.timeoutUntil))
        throw new TypeError('different timeout');
    } catch { return retry(call, 'PROTOCOL'); }
  }
  return newMutationBranch(success, change, client.receipt(call, change.userId));
}

async function channelWrite(client: DiscordClient, call: Call, id: string, method: string, success: string,
  decode: Decode<models.Channel>, payload?: Document): Promise<MutationAttempt<models.Channel>> {
  const result = await client.exchange(call, call.operation.operationId, method, `/channels/${id}`, id, payload);
  if ('outcome' in result) return mutationOutcome(result.outcome, zeroChannel);
  try { return newMutationBranch(success, decode(result.response.body), client.receipt(call, id)); }
  catch { return retry(call, 'PROTOCOL'); }
}

async function read<Output>(client: DiscordClient, call: Call, path: string, id: string, empty: Output,
  success: string, decode: Decode<Output>): Promise<QueryAttempt<Output>> {
  const result = await client.exchange(call, call.operation.operationId, 'GET', path, id);
  if ('outcome' in result) return queryOutcome(result.outcome, empty);
  const receipt = client.receipt(call, id);
  try { return newQueryBranch(success, decode(result.response.body), receipt); }
  catch { return newQueryBranch('invalidResponse', empty, receipt, failure(call, 'PROTOCOL')); }
}

function memberPage(body: Uint8Array, limit: number): models.GuildMemberPage {
  const entries = array(body);
  if (entries.length > limit) throw new TypeError('oversized member page');
  const members = entries.map(entry => {
    const item = object(entry), userId = optionalText(object(item.user ?? {}), 'id');
    const roles = item.roles ?? [];
    if (!isID(userId) || !Array.isArray(roles) || !roles.every(isID)) throw new TypeError('invalid member identity');
    const nickname = optionalText(item, 'nick');
    const timeoutUntil = optionalText(item, 'communication_disabled_until');
    if (timeoutUntil) timeoutInstant(timeoutUntil);
    return { userId, roleIds: roles, ...(nickname ? { nickname } : {}), ...(timeoutUntil ? { timeoutUntil } : {}) };
  });
  return { members, ...(members.length === limit ? { nextAfter: members.at(-1)!.userId } : {}) };
}

function definiteCreationRefusal(exchange: FencedExchange): boolean {
  if (exchange.error || !refusalStatuses.has(exchange.status)) return false;
  try {
    const fields = decodeObject(exchange.body);
    return typeof fields.code === 'number' && Number.isInteger(fields.code) && fields.code > 0 &&
      !!optionalText(fields, 'message') && !optionalText(fields, 'id');
  } catch { return false; }
}

function array(body: Uint8Array): unknown[] {
  const value: unknown = JSON.parse(Buffer.from(body).toString());
  if (!Array.isArray(value)) throw new TypeError('expected provider array');
  return value;
}

function object(value: unknown): Document {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('expected provider object');
  return value as Document;
}

function optionalText(value: Document, key: string): string {
  const field = value[key];
  if (field == null) return '';
  if (typeof field !== 'string') throw new TypeError('expected provider string');
  return field;
}

function timeoutInstant(value: string): string {
  const parts = /^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:[.,](\d+))?(Z|[+-]\d\d:\d\d)$/.exec(value);
  if (!parts) throw new TypeError('expected an RFC3339 timestamp');
  const fraction = parts[2]?.slice(0, 9);
  return decodeTime(parts[1] + (fraction ? '.' + fraction : '') + parts[3]);
}

function isID(value: unknown): value is string {
  return typeof value === 'string' && value.length >= 17 && value.length <= 20 && !/[^0-9]/.test(value);
}

function validUnicode(value: string, maximum: number): boolean {
  return [...value].length <= maximum && Buffer.from(value, 'utf8').toString('utf8') === value;
}

function validName(value: string): boolean {
  return !!trimGoWhitespace(value) && validUnicode(value, 100);
}

function memberPath(guildId: string, userId: string): string {
  return `/guilds/${guildId}/members/${userId}`;
}

function messagePath(channelId: string, messageId: string): string {
  return `/channels/${channelId}/messages/${messageId}`;
}

function failure(call: Call, kind: Failure['kind']): Failure {
  return { kind, provider: 'discord', operation: call.operation.operationId, message: 'Discord request failed: ' + kind };
}

function queryDefect<Output>(call: Call, empty: Output): QueryAttempt<Output> {
  return newQueryBranch('defect', empty, {}, failure(call, 'VALIDATION'));
}

function mutationDefect<Output>(call: Call, empty: Output): MutationAttempt<Output> {
  return newMutationBranch('defect', empty, {}, failure(call, 'VALIDATION'));
}

function retry<Output>(call: Call, kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(call, kind), delay);
}

function uncertain(call: Call): MutationAttempt<models.Channel> {
  return newMutationUncertain(zeroChannel, failure(call, 'TRANSPORT'), { callId: call.id, provider: 'discord' });
}

function unknownOutcome(call: Call, canResend: boolean, delay = 0): MutationAttempt<models.Channel> {
  return canResend ? retry(call, 'AVAILABILITY', delay) : uncertain(call);
}
