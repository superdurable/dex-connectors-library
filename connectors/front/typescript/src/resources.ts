// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain,
  newQueryBranch, newQueryRetry, type Call, type Mutation, type MutationAttempt,
  type Query, type QueryAttempt, type ReceiptDraft,
} from '@superdurable/connectors-sdk';
import { CheckpointError, InsufficientTimeError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import type { FrontClient, FrontExchange } from './client.js';
import { buildReplyHTML, definiteRefusalStatuses, effectiveMaxSends, goPathEscape, isRetry } from './operations.js';
import { array, comment, contact, decode, identifiers, message, object, page, string } from './wire.js';
import {
  GetContactDefinition,
  ListContactsDefinition,
  ListInboxesDefinition,
  ListTagsDefinition,
  ListTeammatesDefinition,
  GetMessageDefinition,
  ListConversationMessagesDefinition,
  ListConversationCommentsDefinition,
  SendNewMessageDefinition,
} from './generated/definitions.js';
import type {
  GetContactInput,
  Contact,
  ListContactsInput,
  ContactsPage,
  ListInboxesInput,
  DirectoryPage,
  ListTagsInput,
  ListTeammatesInput,
  GetMessageInput,
  Message,
  ListConversationMessagesInput,
  MessagesPage,
  ListConversationCommentsInput,
  CommentsPage,
  SendNewMessageInput,
  SentMessage,
  DirectoryRecord,
} from './generated/models.js';

/** Read one Front contact by its contact ID. */
export class GetContactOperation implements Query<GetContactInput, Contact> {
  /** Bind this operation to the Front client. */
  constructor(private readonly client: FrontClient) {}

  /** Return the generated operation definition. */
  definition() { return GetContactDefinition; }

  /** Read one Front contact by its contact ID. */
  async invoke(call: Call, input: GetContactInput): Promise<QueryAttempt<Contact>> {
    return readOne(this.client, call, '/contacts/', input.contactId, identifiers.contact, { id: '' }, contact);
  }
}

/** List one bounded page of Front contacts. */
export class ListContactsOperation implements Query<ListContactsInput, ContactsPage> {
  /** Bind this operation to the Front client. */
  constructor(private readonly client: FrontClient) {}

  /** Return the generated operation definition. */
  definition() { return ListContactsDefinition; }

  /** List one bounded page of Front contacts. */
  async invoke(call: Call, input: ListContactsInput): Promise<QueryAttempt<ContactsPage>> {
    return readPaginated(this.client, call, '/contacts', input, { contacts: [] }, contact,
      (contacts, nextPageToken) => ({ contacts, ...nextPage(nextPageToken) }));
  }
}

/** List the Front inboxes visible to the connection. */
export class ListInboxesOperation implements Query<ListInboxesInput, DirectoryPage> {
  /** Bind this operation to the Front client. */
  constructor(private readonly client: FrontClient) {}

  /** Return the generated operation definition. */
  definition() { return ListInboxesDefinition; }

  /** List the Front inboxes visible to the connection. */
  async invoke(call: Call, _input: ListInboxesInput): Promise<QueryAttempt<DirectoryPage>> {
    return readDirectory(this.client, call, '/inboxes', 'inbox');
  }
}

/** List one bounded page of Front tags. */
export class ListTagsOperation implements Query<ListTagsInput, DirectoryPage> {
  /** Bind this operation to the Front client. */
  constructor(private readonly client: FrontClient) {}

  /** Return the generated operation definition. */
  definition() { return ListTagsDefinition; }

  /** List one bounded page of Front tags. */
  async invoke(call: Call, input: ListTagsInput): Promise<QueryAttempt<DirectoryPage>> {
    return readPaginated(this.client, call, '/tags', input, { records: [] }, wire => directoryRecord(wire, 'tag'),
      (records, nextPageToken) => ({ records, ...nextPage(nextPageToken) }));
  }
}

/** List the Front teammates visible to the connection. */
export class ListTeammatesOperation implements Query<ListTeammatesInput, DirectoryPage> {
  /** Bind this operation to the Front client. */
  constructor(private readonly client: FrontClient) {}

  /** Return the generated operation definition. */
  definition() { return ListTeammatesDefinition; }

  /** List the Front teammates visible to the connection. */
  async invoke(call: Call, _input: ListTeammatesInput): Promise<QueryAttempt<DirectoryPage>> {
    return readDirectory(this.client, call, '/teammates', 'teammate');
  }
}

/** Read one Front message by its message ID. */
export class GetMessageOperation implements Query<GetMessageInput, Message> {
  /** Bind this operation to the Front client. */
  constructor(private readonly client: FrontClient) {}

  /** Return the generated operation definition. */
  definition() { return GetMessageDefinition; }

  /** Read one Front message by its message ID. */
  async invoke(call: Call, input: GetMessageInput): Promise<QueryAttempt<Message>> {
    return readOne(this.client, call, '/messages/', input.messageId, identifiers.message,
      { id: '', isInbound: false, createdAt: '0001-01-01T00:00:00Z' }, message);
  }
}

/** List one bounded page of messages in a Front conversation. */
export class ListConversationMessagesOperation implements Query<ListConversationMessagesInput, MessagesPage> {
  /** Bind this operation to the Front client. */
  constructor(private readonly client: FrontClient) {}

  /** Return the generated operation definition. */
  definition() { return ListConversationMessagesDefinition; }

  /** List one bounded page of messages in a Front conversation. */
  async invoke(call: Call, input: ListConversationMessagesInput): Promise<QueryAttempt<MessagesPage>> {
    const empty: MessagesPage = { messages: [] };
    if (!identifiers.conversation.test(input.conversationId)) return queryDefect(this.client, call, empty);
    return readPaginated(this.client, call, `/conversations/${input.conversationId}/messages`, input, empty, message,
      (messages, nextPageToken) => ({ messages, ...nextPage(nextPageToken) }), input.conversationId);
  }
}

/** List internal comments in a Front conversation. */
export class ListConversationCommentsOperation implements Query<ListConversationCommentsInput, CommentsPage> {
  /** Bind this operation to the Front client. */
  constructor(private readonly client: FrontClient) {}

  /** Return the generated operation definition. */
  definition() { return ListConversationCommentsDefinition; }

  /** List internal comments in a Front conversation. */
  async invoke(call: Call, input: ListConversationCommentsInput): Promise<QueryAttempt<CommentsPage>> {
    const empty: CommentsPage = { comments: [] };
    if (!identifiers.conversation.test(input.conversationId)) return queryDefect(this.client, call, empty);
    return query(this.client, call, `/conversations/${input.conversationId}/comments`, undefined, empty, 'listed',
      body => ({ comments: requiredResults(decode(body)._results).map(comment) }), input.conversationId);
  }
}

/** Send a message that starts a Front conversation. */
export class SendNewMessageOperation implements Mutation<SendNewMessageInput, SentMessage> {
  /** Bind this operation to the Front client. */
  constructor(private readonly client: FrontClient) {}

  /** Return the generated operation definition. */
  definition() { return SendNewMessageDefinition; }

  /** Use the call identity for the durable dispatch claim. */
  idempotencyKey(callId: string): string { return callId; }

  /** Send a message that starts a Front conversation. */
  async invoke(call: Call, input: SendNewMessageInput): Promise<MutationAttempt<SentMessage>> {
    return sendNewMessage(this.client, call, input);
  }
}

type Document = ReturnType<typeof object>;
type PageInput = { pageSize?: number | undefined; pageToken?: string | undefined };

function nextPage(nextPageToken: string) {
  return nextPageToken ? { nextPageToken } : {};
}

function requiredResults(value: unknown): Document[] {
  if (!Array.isArray(value)) throw new Error('the page has no list');
  return array(value).map(object);
}

function directoryRecord(wire: Document, kind: 'inbox' | 'tag' | 'teammate'): DirectoryRecord {
  const id = string(wire.id);
  const name = string(wire.name);
  const firstName = string(wire.first_name);
  const lastName = string(wire.last_name);
  const displayName = kind === 'teammate' ? `${firstName} ${lastName}`.trim() : name;
  if (!identifiers[kind].test(id) || !displayName) throw new Error('invalid Front resource identity');
  return { id, name: displayName };
}

function readDirectory(client: FrontClient, call: Call, path: string, kind: 'inbox' | 'teammate') {
  return readPage<DirectoryRecord, DirectoryPage>(client, call, path, undefined, { records: [] },
    wire => directoryRecord(wire, kind), (records, nextPageToken) => ({ records, ...nextPage(nextPageToken) }));
}

function readOne<Output extends { id: string }>(
  client: FrontClient, call: Call, path: string, id: string, pattern: RegExp,
  empty: Output, read: (wire: Document) => Output,
): Promise<QueryAttempt<Output>> {
  if (!pattern.test(id)) return Promise.resolve(queryDefect(client, call, empty));
  return query(client, call, path + id, undefined, empty, 'found', body => {
    const output = read(decode(body));
    if (output.id !== id) throw new Error('Front returned a different resource ID');
    return output;
  }, id);
}

function readPaginated<Record, Output>(
  client: FrontClient, call: Call, path: string, input: PageInput, empty: Output,
  read: (wire: Document) => Record, makePage: (records: Record[], token: string) => Output, id?: string,
): Promise<QueryAttempt<Output>> {
  const size = input.pageSize ?? 0;
  if (!Number.isInteger(size) || size < 0 || size > 100 ||
      (input.pageToken && !identifiers.pageToken.test(input.pageToken))) {
    return Promise.resolve(queryDefect(client, call, empty));
  }
  const parameters = new URLSearchParams({ limit: String(size || 25) });
  if (input.pageToken) parameters.set('page_token', input.pageToken);
  return readPage(client, call, path, parameters, empty, read, makePage, id);
}

function readPage<Record, Output>(
  client: FrontClient, call: Call, path: string, parameters: URLSearchParams | undefined,
  empty: Output, read: (wire: Document) => Record,
  makePage: (records: Record[], token: string) => Output, id?: string,
): Promise<QueryAttempt<Output>> {
  return query(client, call, path, parameters, empty, 'listed', body => {
    const answer = page(body);
    return makePage(answer.results.map(record => read(record)), client.nextPageToken(answer.next, path));
  }, id);
}

function queryDefect<Output>(client: FrontClient, call: Call, empty: Output): QueryAttempt<Output> {
  return newQueryBranch('defect', empty, {},
    client.failure('VALIDATION', call.operation.operationId, 'the Front resource ID or page input is invalid'));
}

async function query<Output>(
  client: FrontClient, call: Call, path: string, parameters: URLSearchParams | undefined,
  empty: Output, branch: string, read: (body: Uint8Array) => Output, id?: string,
): Promise<QueryAttempt<Output>> {
  const selected = await client.resolveToken(call);
  if ('failure' in selected) return newQueryBranch('defect', empty, {}, selected.failure);
  const operation = call.operation.operationId;
  const result = await client.exchange(call, selected.token, operation, {
    method: 'GET', path, ...(parameters ? { query: parameters } : {}),
  });
  const receipt = client.receipt(call, id);
  if (result.outcome !== 'succeeded') return queryFailure(result, empty, receipt, Boolean(id));
  try {
    return newQueryBranch(branch, read(result.response!.body), receipt);
  } catch {
    return newQueryBranch('invalidResponse', empty, receipt,
      client.failure('PROTOCOL', operation, 'Front returned an invalid resource response'));
  }
}

function queryFailure<Output>(
  result: FrontExchange, empty: Output, receipt: ReceiptDraft, allowsNotFound: boolean,
): QueryAttempt<Output> {
  if (isRetry(result)) return newQueryRetry(result.failure!, result.retryAfterMs);
  if (result.outcome === 'defect') return newQueryBranch('defect', empty, {}, result.failure);
  if (result.outcome === 'invalid') return newQueryBranch('invalidResponse', empty, receipt, result.failure);
  const branch = allowsNotFound && result.outcome === 'notFound' ? 'notFound' : 'providerRejected';
  return newQueryBranch(branch, empty, receipt, result.failure);
}

const sendOperation = 'sendNewMessage';
const emptySend: SentMessage = { messageUid: '' };
const messageUID = /^[A-Za-z0-9]{1,64}$/;

async function sendNewMessage(
  client: FrontClient, call: Call, input: SendNewMessageInput,
): Promise<MutationAttempt<SentMessage>> {
  if (!validSend(input)) {
    return newMutationBranch('defect', emptySend, {},
      client.failure('VALIDATION', sendOperation, 'channelAddress, to, text, or authorId is invalid'));
  }
  const maxSends = definitionMaxSends(SendNewMessageDefinition);
  let fence: Fence;
  try {
    fence = newFence(call, SendNewMessageDefinition.stepDefaults.executeMethodTimeoutMs!, { maxSends });
  } catch {
    return newMutationBranch('defect', emptySend, {},
      client.failure('LOCAL_DEFECT', sendOperation, 'the dispatch fence is unavailable'));
  }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return retrySend(client, 'the dispatch checkpoint is unreadable');
  const uid = decision.marker?.providerId ?? '';
  if (decision.kind === 'readBackRequired' || (decision.kind === 'readBackThenResendAllowed' && uid)) {
    return readBackMessage(client, call, uid);
  }
  const priorSends = decision.priorSendUpperBound ?? 0;
  const selected = await client.resolveToken(call);
  if ('failure' in selected) {
    if (priorSends > 0) return uncertainSend(client, call, 'an earlier message send may have succeeded');
    try {
      await fence.recordNotSent();
    } catch {
      return retrySend(client, 'the credential checkpoint is unavailable');
    }
    return selected.terminal ? newMutationBranch('defect', emptySend, {}, selected.failure) : newMutationRetry(selected.failure);
  }
  const path = `/channels/alt:address:${goPathEscape(input.channelAddress)}/messages`;
  const payload = {
    to: input.to, body: buildReplyHTML(input.text), text: input.text,
    ...(input.subject ? { subject: input.subject } : {}),
    ...(input.authorId ? { author_id: input.authorId } : {}),
  };
  let result: FrontExchange;
  try {
    result = await fence.dispatch(signal => client.exchange(call, selected.token, sendOperation, {
      method: 'POST', path, payload, signal,
    }));
  } catch (error) {
    if (error instanceof CheckpointError || error instanceof InsufficientTimeError) {
      return retrySend(client, 'the message was not sent before the checkpoint');
    }
    return uncertainSend(client, call, 'the message dispatch outcome is unknown');
  }
  return classifySend(client, call, fence, result, priorSends, priorSends + 1 >= effectiveMaxSends(call, maxSends));
}

async function classifySend(
  client: FrontClient, call: Call, fence: Fence, result: FrontExchange, priorSends: number, finalSend: boolean,
): Promise<MutationAttempt<SentMessage>> {
  const status = result.response?.status ?? 0;
  if (status >= 200 && status < 300) {
    const uid = result.outcome === 'succeeded' ? acceptedUID(result.response!.body) : '';
    if (uid) {
      try {
        await fence.recordProviderId(uid);
      } catch {
        // Front already confirmed acceptance.
      }
      return sent(client, call, uid);
    }
    const reason = 'Front accepted the message without a usable UID';
    return finalSend ? uncertainSend(client, call, reason) : newMutationRetry(client.failure('PROTOCOL', sendOperation, reason));
  }
  const firstRefusal = priorSends === 0 &&
    (result.outcome === 'rejected' || result.outcome === 'notFound') && definiteRefusal(result);
  if (firstRefusal || result.outcome === 'notSent' || result.outcome === 'rateLimited' ||
      (result.outcome === 'unconfirmed' && status === 503)) {
    try {
      await fence.recordCanResend();
    } catch {
      return retrySend(client, 'the resend checkpoint is unavailable');
    }
    if (firstRefusal) return newMutationBranch('providerRejected', emptySend, client.receipt(call), result.failure);
    return newMutationRetry(result.failure!, result.retryAfterMs);
  }
  if (result.outcome === 'defect' && priorSends === 0) return newMutationBranch('defect', emptySend, {}, result.failure);
  if (!finalSend && (result.outcome === 'unconfirmed' || result.outcome === 'rejected' || result.outcome === 'notFound')) {
    return newMutationRetry(result.failure!, result.retryAfterMs);
  }
  return uncertainSend(client, call, 'the message outcome is unknown');
}

async function readBackMessage(client: FrontClient, call: Call, uid: string): Promise<MutationAttempt<SentMessage>> {
  if (!messageUID.test(uid)) return uncertainSend(client, call, 'the prior message has no valid UID for read-back', uid);
  const selected = await client.resolveToken(call);
  if ('failure' in selected) {
    return selected.terminal
      ? uncertainSend(client, call, 'reconnect the Front connection before checking for the message', uid)
      : newMutationRetry(selected.failure);
  }
  const result = await client.exchange(call, selected.token, sendOperation, { method: 'GET', path: `/messages/alt:uid:${uid}` });
  if (result.outcome === 'succeeded') return sent(client, call, uid);
  if (isRetry(result) || result.outcome === 'notFound') return newMutationRetry(result.failure!, result.retryAfterMs);
  return uncertainSend(client, call, 'Front could not confirm the accepted message', uid);
}

function validSend(input: SendNewMessageInput): boolean {
  if (!input.channelAddress || Buffer.byteLength(input.channelAddress) > 254 ||
      /[/?#\r\n\t ]/.test(input.channelAddress) || !input.to?.length || input.to.length > 100 ||
      !input.text.trim() || Buffer.byteLength(input.text) > 65_536 ||
      Buffer.byteLength(input.subject ?? '') > 998 ||
      (input.authorId && !identifiers.teammate.test(input.authorId))) return false;
  return input.to.every(recipient => recipient && Buffer.byteLength(recipient) <= 254 && !/[\r\n]/.test(recipient));
}

function acceptedUID(body: Uint8Array): string {
  try {
    const uid = string(decode(body).message_uid);
    return messageUID.test(uid) ? uid : '';
  } catch {
    return '';
  }
}

function definiteRefusal(result: FrontExchange): boolean {
  if (!result.response || result.isErrorBodyUnreadable || !definiteRefusalStatuses.has(result.response.status)) return false;
  try {
    const response = decode(result.response.body);
    const error = object(response._error);
    return error.status === result.response.status && Boolean(string(error.title) && string(error.message)) && response.uid == null && response.message_uid == null;
  } catch {
    return false;
  }
}

function sent(client: FrontClient, call: Call, uid: string): MutationAttempt<SentMessage> {
  return newMutationBranch('sent', { messageUid: uid }, client.receipt(call, uid));
}

function retrySend(client: FrontClient, message: string): MutationAttempt<SentMessage> {
  return newMutationRetry(client.failure('AVAILABILITY', sendOperation, message));
}

function uncertainSend(client: FrontClient, call: Call, message: string, uid = ''): MutationAttempt<SentMessage> {
  return newMutationUncertain({ messageUid: uid }, client.failure('AVAILABILITY', sendOperation, message), client.receipt(call, uid));
}
