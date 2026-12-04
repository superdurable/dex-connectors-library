// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { createHash } from 'node:crypto';
import { definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry, zeroReceipt, type Call, type CallID, type Failure, type IdempotencyKey, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt, type QueryDefinition } from '@superdurable/connectors-sdk';
import { ChangeMessageVisibilityDefinition, CreateQueueDefinition, DeleteMessageDefinition, DeleteQueueDefinition, GetQueueAttributesDefinition, GetQueueURLDefinition, ListQueuesDefinition, ReceiveMessagesDefinition, SendMessageDefinition, SetQueueAttributeDefinition } from './generated/definitions.js';
import { ChangeMessageVisibilityInputSchema, DeleteMessageInputSchema, ReceiveMessagesInputSchema, type ChangedMessageVisibility, type ChangeMessageVisibilityInput, type DeletedMessage, type DeleteMessageInput, type Message, type ReceivedMessages, type ReceiveMessagesInput, type CreateQueueInput, type ListQueuesInput, type QueueAttributes, type QueueIdentity, type QueueNameInput, type QueuePage, type QueueURLInput, type SendMessageInput, type SentMessage, type SetQueueAttributeInput } from './generated/models.js';
import { classifyResponse, header, receiveSystemAttributes, type QueueAddress, type SQSClient, type SQSResponse } from './client.js';
import { parseRetryAfter } from '@superdurable/connectors-sdk/providerhttp';
import { DispatchNotAllowedError, newFence, type Fence } from '@superdurable/connectors-sdk/singledispatch';
import { isValidQueueName, parseQueueURL } from './queue_address.js';

const provider = 'amazon-sqs';
const printable = /^[\x21-\x7e]+$/;
const messageAttributeName = /^[A-Za-z0-9_.-]{1,256}$/;
const zeroReceived: ReceivedMessages = { queueUrl: '' };
const zeroDeleted: DeletedMessage = { queueUrl: '' };
const zeroChanged: ChangedMessageVisibility = { queueUrl: '', visibilityTimeoutSeconds: 0, visibleAfter: '0001-01-01T00:00:00Z' };

function failure(operation: string, kind: Failure['kind'], message: string): Failure { return { provider, operation, kind, message }; }
function defect<Output>(operation: string, output: Output, message: string): MutationAttempt<Output> {
  return newMutationBranch('defect', output, zeroReceipt(), failure(operation, 'VALIDATION', message));
}
function credentialsRetry<Output>(operation: string): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, 'AVAILABILITY', 'SQS connection credentials are temporarily unavailable; nothing was sent'));
}
function credentialsDefect<Output>(operation: string, output: Output): MutationAttempt<Output> {
  return newMutationBranch('defect', output, zeroReceipt(), failure(operation, 'AUTHENTICATION', 'SQS connection credentials are unavailable; save an access key ID and secret access key for the connection'));
}
function transportRetry<Output>(operation: string, subject: string): MutationAttempt<Output> {
  return newMutationRetry(failure(operation, 'TRANSPORT', `SQS could not be reached or did not finish the ${subject}`));
}
function validReceiptHandle(handle: string): boolean { return !!handle && Buffer.byteLength(handle) <= 4096 && printable.test(handle); }
function validMessageId(id: string): boolean { return Buffer.byteLength(id) <= 128 && (!id || printable.test(id)); }
function acknowledgementInput(client: SQSClient, queueUrl: string | undefined, handle: string, messageId: string | undefined): QueueAddress {
  const queue = client.resolveQueue(queueUrl);
  if (!validReceiptHandle(handle)) throw new TypeError('receiptHandle must be the handle receiveMessages returned for the message');
  if (!validMessageId(messageId ?? '')) throw new TypeError('messageId must be blank or the message ID receiveMessages returned');
  return queue;
}
function classifyAcknowledgement<Output>(call: Call, client: SQSClient, response: SQSResponse, credentials: NonNullable<Awaited<ReturnType<SQSClient['resolveCredentials']>>>, operation: string, subject: string, output: Output, objectId: string): MutationAttempt<Output> | undefined {
  if (response.status >= 200 && response.status < 300) return undefined;
  const classified = classifyResponse(operation, subject, response, credentials, client.now());
  if (classified.branch === 'retry') return newMutationRetry(classified.failure, classified.retryAfterMs);
  return newMutationBranch(classified.branch, output, client.receipt(call, response, objectId), classified.failure);
}

/** Receive a verified message batch from a standard or FIFO queue. */
export class ReceiveMessagesOperation implements Mutation<ReceiveMessagesInput, ReceivedMessages> {
  /** Bind one SQS client. */ constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */ definition() { return ReceiveMessagesDefinition; }
  /** Reuse the call ID for FIFO receive deduplication. */ idempotencyKey(callId: string): string { return callId; }
  /** Validate, sign, send, and classify one receive attempt. */
  async invoke(call: Call, input: ReceiveMessagesInput): Promise<MutationAttempt<ReceivedMessages>> {
    const operation = 'receiveMessages';
    if (!ReceiveMessagesInputSchema.safeParse(input).success) return defect(operation, zeroReceived, 'SQS receive input is invalid');
    let queue: QueueAddress;
    try { queue = this.client.resolveQueue(input.queueUrl); }
    catch (error) { return defect(operation, zeroReceived, (error as Error).message); }
    const max = input.maxMessages || this.client.maxMessagesPerReceive;
    if (!Number.isSafeInteger(max) || max < 1 || max > 10) return defect(operation, zeroReceived, "maxMessages must be from 1 to 10, or zero for the connection's maxMessagesPerReceive");
    const wait = input.waitTimeSeconds ?? this.client.receiveWaitSeconds;
    if (!Number.isSafeInteger(wait) || wait < 0 || wait > 20) return defect(operation, zeroReceived, 'waitTimeSeconds must be from 0 to 20');
    const visibility = input.visibilityTimeoutSeconds;
    if (visibility !== undefined && (!Number.isSafeInteger(visibility) || visibility < 0 || visibility > 43200)) return defect(operation, zeroReceived, 'visibilityTimeoutSeconds must be from 0 to 43200');
    const attemptId = call.idempotencyKey ?? '';
    if (queue.isFIFO && (!attemptId || Buffer.byteLength(attemptId) > 128 || !printable.test(attemptId))) return defect(operation, zeroReceived, 'idempotency key is missing or not a valid ReceiveRequestAttemptId');
    const credentials = await this.client['resolveCredentialsOrTransient'](call);
    if (credentials === null) return credentialsRetry(operation);
    if (!credentials) return credentialsDefect(operation, zeroReceived);
    const batch: ReceivedMessages = { queueUrl: queue.url, ...(queue.isFIFO ? { isFifo: true } : {}) };
    const attributes = receiveSystemAttributes();
    const request = { QueueUrl: queue.url, MaxNumberOfMessages: max, WaitTimeSeconds: wait,
      ...(visibility !== undefined ? { VisibilityTimeout: visibility } : {}),
      AttributeNames: attributes, MessageSystemAttributeNames: attributes, MessageAttributeNames: ['All'],
      ...(queue.isFIFO ? { ReceiveRequestAttemptId: attemptId } : {}) };
    let response: SQSResponse;
    try { response = await this.client.exchange(call, credentials, 'ReceiveMessage', request); }
    catch { return transportRetry(operation, 'receive'); }
    if (response.status < 200 || response.status >= 300) {
      const classified = classifyResponse(operation, 'receive', response, credentials, this.client.now());
      if (classified.branch === 'retry') return newMutationRetry(classified.failure, classified.retryAfterMs);
      return newMutationBranch('providerRejected', batch, this.client.receipt(call, response, queue.url), classified.failure);
    }
    const receipt = this.client.receipt(call, response, queue.url);
    if (response.isTooLarge) return newMutationBranch('invalidResponse', batch, receipt, failure(operation, 'RESPONSE_TOO_LARGE', 'SQS receive batch exceeds maxResponseBytes; lower maxMessages'));
    const body = Buffer.from(response.body).toString('utf8');
    if ([credentials.secretAccessKey.reveal(), credentials.sessionToken?.reveal()].some(secret => secret && body.includes(secret))) return newMutationBranch('invalidResponse', batch, receipt, failure(operation, 'PROTOCOL', "SQS receive batch contains the connection's credentials"));
    try {
      const messages = decodeMessages(body, max);
      if (messages.length) batch.messages = messages;
      return newMutationBranch(messages.length ? 'received' : 'empty', batch, receipt);
    } catch (error) {
      return newMutationBranch('invalidResponse', batch, receipt, failure(operation, 'PROTOCOL', `SQS returned an invalid receive batch: ${(error as Error).message}`));
    }
  }
}

/** Acknowledge one received SQS delivery by receipt handle. */
export class DeleteMessageOperation implements Mutation<DeleteMessageInput, DeletedMessage> {
  /** Bind one SQS client. */ constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */ definition() { return DeleteMessageDefinition; }
  /** Stable mutation key for Dex retries. */ idempotencyKey(callId: string): string { return callId; }
  /** Validate, sign, send, and classify one delete attempt. */
  async invoke(call: Call, input: DeleteMessageInput): Promise<MutationAttempt<DeletedMessage>> {
    const operation = 'deleteMessage';
    if (!DeleteMessageInputSchema.safeParse(input).success) return defect(operation, zeroDeleted, 'SQS delete input is invalid');
    let queue: QueueAddress;
    try { queue = acknowledgementInput(this.client, input.queueUrl, input.receiptHandle, input.messageId); }
    catch (error) { return defect(operation, zeroDeleted, (error as Error).message); }
    const credentials = await this.client['resolveCredentialsOrTransient'](call);
    if (credentials === null) return credentialsRetry(operation);
    if (!credentials) return credentialsDefect(operation, zeroDeleted);
    const deleted: DeletedMessage = { queueUrl: queue.url, ...(input.messageId ? { messageId: input.messageId } : {}) };
    const objectId = input.messageId ? `${queue.url}#${input.messageId}` : queue.url;
    let response: SQSResponse;
    try { response = await this.client.exchange(call, credentials, 'DeleteMessage', { QueueUrl: queue.url, ReceiptHandle: input.receiptHandle }); }
    catch { return transportRetry(operation, 'message deletion'); }
    const error = classifyAcknowledgement(call, this.client, response, credentials, operation, 'message deletion', deleted, objectId);
    return error ?? newMutationBranch('deleted', deleted, this.client.receipt(call, response, objectId));
  }
}

/** Release or extend one received SQS delivery. */
export class ChangeMessageVisibilityOperation implements Mutation<ChangeMessageVisibilityInput, ChangedMessageVisibility> {
  /** Bind one SQS client. */ constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */ definition() { return ChangeMessageVisibilityDefinition; }
  /** Stable mutation key for Dex retries. */ idempotencyKey(callId: string): string { return callId; }
  /** Validate, sign, send, and classify one visibility attempt. */
  async invoke(call: Call, input: ChangeMessageVisibilityInput): Promise<MutationAttempt<ChangedMessageVisibility>> {
    const operation = 'changeMessageVisibility';
    if (!ChangeMessageVisibilityInputSchema.safeParse(input).success) return defect(operation, zeroChanged, 'SQS visibility input is invalid');
    let queue: QueueAddress;
    try { queue = acknowledgementInput(this.client, input.queueUrl, input.receiptHandle, input.messageId); }
    catch (error) { return defect(operation, zeroChanged, (error as Error).message); }
    if (!Number.isSafeInteger(input.visibilityTimeoutSeconds) || input.visibilityTimeoutSeconds < 0 || input.visibilityTimeoutSeconds > 43200) return defect(operation, zeroChanged, 'visibilityTimeoutSeconds must be from 0 to 43200');
    const credentials = await this.client['resolveCredentialsOrTransient'](call);
    if (credentials === null) return credentialsRetry(operation);
    if (!credentials) return credentialsDefect(operation, zeroChanged);
    const changed: ChangedMessageVisibility = { queueUrl: queue.url, ...(input.messageId ? { messageId: input.messageId } : {}), visibilityTimeoutSeconds: input.visibilityTimeoutSeconds, visibleAfter: '0001-01-01T00:00:00Z' };
    const objectId = input.messageId ? `${queue.url}#${input.messageId}` : queue.url;
    let response: SQSResponse;
    try { response = await this.client.exchange(call, credentials, 'ChangeMessageVisibility', { QueueUrl: queue.url, ReceiptHandle: input.receiptHandle, VisibilityTimeout: input.visibilityTimeoutSeconds }); }
    catch { return transportRetry(operation, 'visibility change'); }
    const classified = classifyAcknowledgement(call, this.client, response, credentials, operation, 'visibility change', changed, objectId);
    // An earlier release may have taken effect, and a released message is no longer in flight.
    const isRepeatedRelease = input.visibilityTimeoutSeconds === 0 && call.context.attempt > 1 && classified?.kind === 'branch' && classified.branch === 'receiptHandleInvalid';
    if (classified && !isRepeatedRelease) return classified;
    const receipt = this.client.receipt(call, response, objectId);
    changed.visibleAfter = new Date(Date.parse(receipt.observedAt) + input.visibilityTimeoutSeconds * 1000).toISOString().replace(/\.000Z$/, 'Z');
    return newMutationBranch('changed', changed, receipt);
  }
}

function decodeMessages(body: string, max: number): Message[] {
  let parsed: unknown;
  try { parsed = JSON.parse(body); } catch { throw new TypeError('the document is not a ReceiveMessage response'); }
  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) throw new TypeError('the document is not a ReceiveMessage response');
  const raw = (parsed as { Messages?: unknown }).Messages;
  if (raw !== undefined && raw !== null && !Array.isArray(raw)) throw new TypeError('the document is not a ReceiveMessage response');
  const entries = (raw ?? []) as unknown[];
  if (entries.length > max) throw new TypeError('the batch holds more messages than requested');
  return entries.map(decodeMessage);
}
function decodeMessage(value: unknown): Message {
  if (!value || typeof value !== 'object' || Array.isArray(value)) throw new TypeError('a message ID is missing or not printable');
  const item = value as Record<string, unknown>;
  const id = item.MessageId;
  const handle = item.ReceiptHandle;
  const body = item.Body;
  if (typeof id !== 'string' || !validMessageId(id) || !id) throw new TypeError('a message ID is missing or not printable');
  if (typeof handle !== 'string' || !validReceiptHandle(handle)) throw new TypeError('a receipt handle is missing or not printable');
  if (typeof body !== 'string') throw new TypeError('a message body is missing or not UTF-8');
  const digest = createHash('md5').update(body).digest('hex');
  if (item.MD5OfBody !== digest) throw new TypeError('a message body does not match its MD5 digest');
  const attributes = item.Attributes && typeof item.Attributes === 'object' ? item.Attributes as Record<string, unknown> : {};
  const count = Number(attributes.ApproximateReceiveCount);
  if (!Number.isSafeInteger(count) || count < 1) throw new TypeError('a receive count is not a positive integer');
  const timestamp = (name: string): string | undefined => {
    const raw = attributes[name];
    if (raw === undefined || raw === '') return undefined;
    if (typeof raw !== 'string' || !/^\d+$/.test(raw) || !Number.isSafeInteger(Number(raw))) throw new TypeError('timestamp is not epoch milliseconds');
    return new Date(Number(raw)).toISOString().replace(/\.000Z$/, 'Z');
  };
  const message: Message = { messageId: id, receiptHandle: handle, body, md5OfBody: digest, receiveCount: count,
    ...(timestamp('SentTimestamp') ? { sentAt: timestamp('SentTimestamp') } : {}),
    ...(timestamp('ApproximateFirstReceiveTimestamp') ? { firstReceivedAt: timestamp('ApproximateFirstReceiveTimestamp') } : {}),
    ...(typeof attributes.MessageGroupId === 'string' && attributes.MessageGroupId ? { messageGroupId: attributes.MessageGroupId } : {}),
    ...(typeof attributes.MessageDeduplicationId === 'string' && attributes.MessageDeduplicationId ? { messageDeduplicationId: attributes.MessageDeduplicationId } : {}),
    ...(typeof attributes.SequenceNumber === 'string' && attributes.SequenceNumber ? { sequenceNumber: attributes.SequenceNumber } : {}) };
  const rawMessageAttributes = item.MessageAttributes;
  if (rawMessageAttributes && typeof rawMessageAttributes === 'object' && !Array.isArray(rawMessageAttributes)) {
    const decoded: NonNullable<Message['messageAttributes']> = {};
    for (const [name, rawValue] of Object.entries(rawMessageAttributes)) {
      const attribute = rawValue as Record<string, unknown>;
      if (!messageAttributeName.test(name) || typeof attribute.DataType !== 'string' || !attribute.DataType || (attribute.StringValue !== undefined && typeof attribute.StringValue !== 'string')) throw new TypeError('a message attribute has an invalid name, data type, or value');
      if (attribute.BinaryValue !== undefined && (typeof attribute.BinaryValue !== 'string' || !/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(attribute.BinaryValue))) throw new TypeError('a message attribute has an invalid name, data type, or value');
      decoded[name] = { dataType: attribute.DataType, ...(attribute.StringValue ? { stringValue: attribute.StringValue } : {}),
        ...(attribute.BinaryValue ? { binaryValue: attribute.BinaryValue as string } : {}) };
    }
    if (Object.keys(decoded).length) message.messageAttributes = decoded;
  }
  return message;
}



/** Send one message to an Amazon SQS queue. */
export class SendMessageOperation implements Mutation<SendMessageInput, SentMessage> {
  /** Bind one SQS client. */
  constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */
  definition(): MutationDefinition { return SendMessageDefinition; }

  /** Use the stable Dex call ID to correlate retries. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Send one message to an Amazon SQS queue. */
  async invoke(call: Call, input: SendMessageInput): Promise<MutationAttempt<SentMessage>> {
    return sendMessage(this.client, call, input);
  }
}


/** List one bounded page of Amazon SQS queues. */
export class ListQueuesOperation implements Query<ListQueuesInput, QueuePage> {
  /** Bind one SQS client. */
  constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */
  definition(): QueryDefinition { return ListQueuesDefinition; }

  /** List one bounded page of Amazon SQS queues. */
  async invoke(call: Call, input: ListQueuesInput): Promise<QueryAttempt<QueuePage>> {
    return listQueues(this.client, call, input);
  }
}


/** Create an Amazon SQS queue with explicit settings. */
export class CreateQueueOperation implements Mutation<CreateQueueInput, QueueIdentity> {
  /** Bind one SQS client. */
  constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */
  definition(): MutationDefinition { return CreateQueueDefinition; }

  /** Use the stable Dex call ID to correlate retries. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Create an Amazon SQS queue with explicit settings. */
  async invoke(call: Call, input: CreateQueueInput): Promise<MutationAttempt<QueueIdentity>> {
    return createQueue(this.client, call, input);
  }
}


/** Resolve an Amazon SQS queue name to its URL. */
export class GetQueueURLOperation implements Query<QueueNameInput, QueueIdentity> {
  /** Bind one SQS client. */
  constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */
  definition(): QueryDefinition { return GetQueueURLDefinition; }

  /** Resolve an Amazon SQS queue name to its URL. */
  async invoke(call: Call, input: QueueNameInput): Promise<QueryAttempt<QueueIdentity>> {
    return getQueueURL(this.client, call, input);
  }
}


/** Read settings from an Amazon SQS queue. */
export class GetQueueAttributesOperation implements Query<QueueURLInput, QueueAttributes> {
  /** Bind one SQS client. */
  constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */
  definition(): QueryDefinition { return GetQueueAttributesDefinition; }

  /** Read settings from an Amazon SQS queue. */
  async invoke(call: Call, input: QueueURLInput): Promise<QueryAttempt<QueueAttributes>> {
    return getQueueAttributes(this.client, call, input);
  }
}


/** Replace one setting on an Amazon SQS queue. */
export class SetQueueAttributeOperation implements Mutation<SetQueueAttributeInput, QueueIdentity> {
  /** Bind one SQS client. */
  constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */
  definition(): MutationDefinition { return SetQueueAttributeDefinition; }

  /** Use the stable Dex call ID to correlate retries. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Replace one setting on an Amazon SQS queue. */
  async invoke(call: Call, input: SetQueueAttributeInput): Promise<MutationAttempt<QueueIdentity>> {
    return setQueueAttribute(this.client, call, input);
  }
}


/** Delete an Amazon SQS queue and its messages. */
export class DeleteQueueOperation implements Mutation<QueueURLInput, QueueIdentity> {
  /** Bind one SQS client. */
  constructor(private readonly client: SQSClient) {}
  /** Return the manifest operation identity. */
  definition(): MutationDefinition { return DeleteQueueDefinition; }

  /** Use the stable Dex call ID to correlate retries. */
  idempotencyKey(callId: CallID): IdempotencyKey { return callId; }

  /** Delete an Amazon SQS queue and its messages. */
  async invoke(call: Call, input: QueueURLInput): Promise<MutationAttempt<QueueIdentity>> {
    return deleteQueue(this.client, call, input);
  }
}


const sendOperation = 'sendMessage';
const queueMissingCodes = new Set(['QueueDoesNotExist', 'AWS.SimpleQueueService.NonExistentQueue']);
const definiteRefusalStatuses = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const queueSettings = new Map<string, readonly [number, number]>([
  ['VisibilityTimeout', [0, 43_200]],
  ['ReceiveMessageWaitTimeSeconds', [0, 20]],
  ['DelaySeconds', [0, 900]],
  ['MaximumMessageSize', [1024, 1_048_576]],
]);

interface QueueFailure {
  branch: 'retry' | 'defect' | 'providerRejected' | 'invalidResponse' | 'missing';
  failure: Failure;
  retryAfterMs: number;
  response?: SQSResponse;
  isDefiniteRefusal?: boolean;
}

async function listQueues(client: SQSClient, call: Call, input: ListQueuesInput): Promise<QueryAttempt<QueuePage>> {
  const operation = 'listQueues';
  const { queueNamePrefix = '', nextToken = '', maxResults = 0 } = input;
  const limit = maxResults || 100;
  const empty = { queueUrls: [] };
  if (!Number.isSafeInteger(limit) || limit < 1 || limit > 1000 || !validText(queueNamePrefix, 80) || !validText(nextToken, 1024)) {
    return queryDefect(operation, empty, 'SQS queue filter or page token is invalid');
  }
  const document = {
    MaxResults: limit, ...(queueNamePrefix ? { QueueNamePrefix: queueNamePrefix } : {}),
    ...(nextToken ? { NextToken: nextToken } : {}),
  };
  const result = await queueRequest(client, call, operation, 'queue list', 'ListQueues', document);
  if ('failure' in result) return queueQueryFailure(result, empty);
  try {
    const reply = queueDocument(result);
    const urls = reply.QueueUrls ?? [];
    const token = reply.NextToken ?? '';
    if (!Array.isArray(urls) || urls.length > limit || typeof token !== 'string' || Buffer.byteLength(token) > 1024) throw new TypeError();
    const queueUrls = urls.map((value: unknown) => {
      if (typeof value !== 'string') throw new TypeError();
      parseQueueURL(value);
      return value;
    });
    return newQueryBranch('page', { queueUrls, ...(token ? { nextToken: token } : {}) });
  } catch { return queryInvalid(operation, empty, 'SQS returned invalid queue list'); }
}

async function createQueue(client: SQSClient, call: Call, input: CreateQueueInput): Promise<MutationAttempt<QueueIdentity>> {
  const operation = 'createQueue';
  const empty = { queueUrl: '' };
  if (!isValidQueueName(input.queueName) || !validQueueCreation(input)) {
    return defect(operation, empty, 'SQS queue name or attributes are invalid');
  }
  const result = await queueRequest(client, call, operation, 'queue creation', 'CreateQueue', {
    QueueName: input.queueName, Attributes: input.attributes ?? null,
  });
  if ('failure' in result) return queueMutationFailure(client, call, result, empty);
  const identity = namedQueueIdentity(result, input.queueName);
  if (!identity) return newMutationRetry(failure(operation, 'PROTOCOL', 'SQS returned invalid created queue URL'));
  return newMutationBranch('created', identity, client.receipt(call, result, identity.queueUrl));
}

async function getQueueURL(client: SQSClient, call: Call, input: QueueNameInput): Promise<QueryAttempt<QueueIdentity>> {
  const operation = 'getQueueURL';
  const empty = { queueUrl: '' };
  if (!isValidQueueName(input.queueName)) return queryDefect(operation, empty, 'SQS queue name is invalid');
  const result = await queueRequest(client, call, operation, 'queue lookup', 'GetQueueUrl', { QueueName: input.queueName });
  if ('failure' in result) return queueQueryFailure(result, empty, true);
  const identity = namedQueueIdentity(result, input.queueName);
  return identity ? newQueryBranch('found', identity) : queryInvalid(operation, empty, 'SQS returned invalid queue URL');
}

async function getQueueAttributes(client: SQSClient, call: Call, input: QueueURLInput): Promise<QueryAttempt<QueueAttributes>> {
  const operation = 'getQueueAttributes';
  const empty = { queueUrl: '', attributes: {} };
  let queue: QueueAddress;
  try { queue = client.resolveQueue(input.queueUrl); }
  catch { return queryDefect(operation, empty, 'SQS queue URL is invalid'); }
  const result = await queueRequest(client, call, operation, 'queue attribute read', 'GetQueueAttributes', {
    QueueUrl: queue.url, AttributeNames: ['All'],
  });
  if ('failure' in result) return queueQueryFailure(result, empty, true);
  try {
    const attributes = queueDocument(result).Attributes;
    if (!isQueueDocument(attributes)) throw new TypeError();
    const entries = Object.entries(attributes);
    if (entries.length > 128) throw new TypeError();
    const values = Object.fromEntries(entries.map(([key, value]) => {
      const text = value ?? '';
      if (!key || !validText(key, 128) || typeof text !== 'string' || Buffer.byteLength(text) > 1 << 20) throw new TypeError();
      return [key, text];
    }));
    return newQueryBranch('found', { queueUrl: queue.url, attributes: values });
  } catch { return queryInvalid(operation, empty, 'SQS returned invalid queue attributes'); }
}

async function setQueueAttribute(client: SQSClient, call: Call, input: SetQueueAttributeInput): Promise<MutationAttempt<QueueIdentity>> {
  const operation = 'setQueueAttribute';
  const empty = { queueUrl: '' };
  let queue: QueueAddress;
  try { queue = client.resolveQueue(input.queueUrl); }
  catch { return defect(operation, empty, 'SQS queue URL is invalid'); }
  if (!validQueueSetting(input.attributeName, input.attributeValue)) return defect(operation, empty, 'SQS queue setting is invalid');
  const result = await queueRequest(client, call, operation, 'queue attribute update', 'SetQueueAttributes', {
    QueueUrl: queue.url, Attributes: { [input.attributeName]: input.attributeValue },
  });
  if ('failure' in result) return queueMutationFailure(client, call, result, empty, queue.url);
  return newMutationBranch('updated', { queueUrl: queue.url }, client.receipt(call, result, queue.url));
}

async function deleteQueue(client: SQSClient, call: Call, input: QueueURLInput): Promise<MutationAttempt<QueueIdentity>> {
  const operation = 'deleteQueue';
  const empty = { queueUrl: '' };
  let queue: QueueAddress;
  try { queue = client.resolveQueue(input.queueUrl); }
  catch { return defect(operation, empty, 'SQS queue URL is invalid'); }
  const result = await queueRequest(client, call, operation, 'queue deletion', 'DeleteQueue', { QueueUrl: queue.url });
  if ('failure' in result) return queueMutationFailure(client, call, result, empty, queue.url);
  return newMutationBranch('deleted', { queueUrl: queue.url }, client.receipt(call, result, queue.url));
}

async function sendMessage(client: SQSClient, call: Call, input: SendMessageInput): Promise<MutationAttempt<SentMessage>> {
  const empty = emptySentMessage();
  let queue: QueueAddress;
  try { queue = client.resolveQueue(input.queueUrl); }
  catch { return defect(sendOperation, empty, 'SQS queue URL is invalid'); }
  const group = input.messageGroupId ?? '';
  const body = typeof input.body === 'string' ? Buffer.from(input.body) : Buffer.alloc(0);
  if (!body.length || body.length > 256 * 1024 || body.toString() !== input.body || queue.isFIFO && !group ||
      group.length > 128 || group && /[^!-~]/.test(group)) {
    return defect(sendOperation, empty, 'SQS message body or group ID is invalid');
  }
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(SendMessageDefinition);
  let fence: Fence;
  try { fence = newFence(call, SendMessageDefinition.stepDefaults.executeMethodTimeoutMs ?? 30_000, { maxSends }); }
  catch { return newMutationBranch('defect', empty, zeroReceipt(), failure(sendOperation, 'LOCAL_DEFECT', 'SQS send fence could not be initialized')); }
  const decision = fence.decide();
  if (decision.kind === 'failClosed') return checkpointRetry('SQS send checkpoint is unavailable');
  if (decision.kind === 'readBackRequired') {
    return newMutationUncertain(empty, failure(sendOperation, 'TRANSPORT', 'SQS send outcome could not be confirmed'), zeroReceipt());
  }
  const priorSends = decision.priorSendUpperBound ?? 0;
  const credentials = await client['resolveCredentialsOrTransient'](call);
  if (credentials === null) return credentialsRetry(sendOperation);
  if (!credentials) {
    try { await fence.recordNotSent(); }
    catch (error) {
      if (!(error instanceof DispatchNotAllowedError)) return checkpointRetry('SQS unsent checkpoint could not be recorded');
    }
    const auth = credentialsFailure(sendOperation);
    return priorSends ? newMutationRetry(auth) : newMutationBranch('defect', empty, zeroReceipt(), auth);
  }
  const request = {
    QueueUrl: queue.url, MessageBody: input.body, ...(group ? { MessageGroupId: group } : {}),
    ...(queue.isFIFO && call.idempotencyKey ? { MessageDeduplicationId: call.idempotencyKey } : {}),
  };
  const finalSend = priorSends + 1 >= maxSends;
  let response: SQSResponse | undefined;
  try {
    response = await fence.dispatch(async signal => {
      try { return await client.exchange(call, credentials, 'SendMessage', request, { signal, responseLimit: 65_536 }); }
      catch { return undefined; }
    });
  } catch { return checkpointRetry('SQS send dispatch checkpoint is unavailable'); }
  if (!response) {
    return sendUnknown(finalSend, failure(sendOperation, 'TRANSPORT', 'SQS could not be reached or did not finish the message send'));
  }
  if (response.status < 200 || response.status >= 300) {
    const classified = classifyResponse(sendOperation, 'message send', response, credentials, client.now());
    const isDeferred = classified.branch === 'retry' && [429, 503].includes(response.status);
    const isFirstRefusal = classified.branch !== 'retry' && !priorSends && isDefiniteRefusal(response.status, classified.code);
    if (isDeferred || isFirstRefusal) {
      try { await fence.recordCanResend(); }
      catch { return checkpointRetry('SQS resend checkpoint could not be recorded'); }
      if (isDeferred) return newMutationRetry(classified.failure, classified.retryAfterMs);
      return newMutationBranch('providerRejected', empty, zeroReceipt(), classified.failure);
    }
    return sendUnknown(finalSend, classified.failure);
  }
  if (response.isTooLarge) {
    return sendUnknown(finalSend, failure(sendOperation, 'TRANSPORT', 'SQS send response was interrupted'));
  }
  const md5OfBody = createHash('md5').update(body).digest('hex');
  try {
    const receipt = queueDocument(response);
    const messageId = receipt.MessageId;
    if (typeof messageId !== 'string' || !messageId || !validMessageId(messageId)
        || receipt.MD5OfMessageBody !== md5OfBody || containsCredential(messageId, credentials)) throw new TypeError();
    return newMutationBranch('sent', { queueUrl: queue.url, messageId, md5OfBody },
      client.receipt(call, response, `${queue.url}#${messageId}`));
  } catch {
    return sendUnknown(finalSend, failure(sendOperation, 'PROTOCOL', 'SQS send response has no usable message ID or checksum'));
  }
}

async function queueRequest(
  client: SQSClient, call: Call, operation: string, subject: string, action: string, request: object,
): Promise<SQSResponse | QueueFailure> {
  const credentials = await client['resolveCredentialsOrTransient'](call);
  if (credentials === null) {
    return { branch: 'retry', failure: failure(operation, 'AVAILABILITY', 'SQS connection credentials are temporarily unavailable; nothing was sent'), retryAfterMs: 0 };
  }
  if (!credentials) return { branch: 'defect', failure: credentialsFailure(operation), retryAfterMs: 0 };
  let response: SQSResponse;
  try { response = await client.exchange(call, credentials, action, request, { sortKeys: true }); }
  catch { return { branch: 'retry', failure: failure(operation, 'TRANSPORT', `SQS ${subject} request failed`), retryAfterMs: 0 }; }
  if (response.status < 200 || response.status >= 300) {
    const classified = classifyResponse(operation, subject, response, credentials, client.now());
    const branch = classified.branch === 'retry' ? 'retry'
      : queueMissingCodes.has(classified.code) ? 'missing' : 'providerRejected';
    return {
      branch, response, failure: classified.failure,
      retryAfterMs: parseRetryAfter(header(response.headers, 'retry-after'), client.now()),
      isDefiniteRefusal: isDefiniteRefusal(response.status, classified.code),
    };
  }
  if (response.isTooLarge) {
    return { branch: 'invalidResponse', failure: failure(operation, 'RESPONSE_TOO_LARGE', `SQS ${subject} response was too large`), retryAfterMs: 0 };
  }
  if (containsCredential(Buffer.from(response.body).toString(), credentials)) {
    return { branch: 'invalidResponse', failure: failure(operation, 'PROTOCOL', 'SQS response contained connection credentials'), retryAfterMs: 0 };
  }
  return response;
}

function queueQueryFailure<Output>(result: QueueFailure, empty: Output, allowsMissing = false): QueryAttempt<Output> {
  if (result.branch === 'retry') return newQueryRetry(result.failure, result.retryAfterMs);
  if (result.branch === 'missing' && allowsMissing) return newQueryBranch('missing', empty);
  const branch = result.branch === 'missing' ? 'providerRejected' : result.branch;
  return newQueryBranch(branch, empty, {}, result.failure);
}

function queueMutationFailure(
  client: SQSClient, call: Call, result: QueueFailure, empty: QueueIdentity, objectId = '',
): MutationAttempt<QueueIdentity> {
  const hasPriorAttempt = call.context.attempt > 1;
  if (result.branch === 'retry' || result.branch === 'invalidResponse' ||
      hasPriorAttempt && result.branch === 'defect' || result.response && (hasPriorAttempt || !result.isDefiniteRefusal)) {
    return newMutationRetry(result.failure, result.retryAfterMs);
  }
  const branch = result.branch === 'defect' ? 'defect' : 'providerRejected';
  const receipt = client.receipt(call, result.response ?? { status: 0, body: new Uint8Array(), isTooLarge: false, headers: {} }, objectId);
  return newMutationBranch(branch, empty, receipt, result.failure);
}

function queryDefect<Output>(operation: string, empty: Output, message: string): QueryAttempt<Output> {
  return newQueryBranch('defect', empty, {}, failure(operation, 'VALIDATION', message));
}

function queryInvalid<Output>(operation: string, empty: Output, message: string): QueryAttempt<Output> {
  return newQueryBranch('invalidResponse', empty, {}, failure(operation, 'PROTOCOL', message));
}

function emptySentMessage(): SentMessage { return { queueUrl: '', messageId: '', md5OfBody: '' }; }

function credentialsFailure(operation: string): Failure {
  return failure(operation, 'AUTHENTICATION', 'SQS connection credentials are unavailable; save an access key ID and secret access key for the connection');
}

function checkpointRetry(message: string): MutationAttempt<SentMessage> {
  return newMutationRetry(failure(sendOperation, 'AVAILABILITY', message));
}

function sendUnknown(finalSend: boolean, outcome: Failure): MutationAttempt<SentMessage> {
  return finalSend ? newMutationUncertain(emptySentMessage(), outcome, zeroReceipt()) : newMutationRetry(outcome);
}

function containsCredential(value: string, credentials: NonNullable<Awaited<ReturnType<SQSClient['resolveCredentials']>>>): boolean {
  return [credentials.secretAccessKey.reveal(), credentials.sessionToken?.reveal()].some(secret => !!secret && value.includes(secret));
}

function isDefiniteRefusal(status: number, code: string): boolean {
  return definiteRefusalStatuses.has(status) && code !== '';
}

function queueDocument(response: SQSResponse): Record<string, unknown> {
  const value: unknown = JSON.parse(Buffer.from(response.body).toString());
  if (value === null) return {};
  if (!isQueueDocument(value)) throw new TypeError('invalid SQS response');
  return value;
}

function isQueueDocument(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function namedQueueIdentity(response: SQSResponse, name: string): QueueIdentity | undefined {
  try {
    const url = queueDocument(response).QueueUrl;
    if (typeof url === 'string' && parseQueueURL(url).name === name) return { queueUrl: url };
  } catch { return undefined; }
  return undefined;
}

function validQueueCreation(input: CreateQueueInput): boolean {
  const attributes = input.attributes ?? {};
  const pairs = Object.entries(attributes);
  if (pairs.length > 6 || input.queueName.endsWith('.fifo') !== (attributes.FifoQueue === 'true')) return false;
  return pairs.every(([key, value]) => key === 'FifoQueue' && value === 'true' || validQueueSetting(key, value));
}

function validQueueSetting(name: string, value: string): boolean {
  const range = queueSettings.get(name);
  if (!range || typeof value !== 'string' || !/^(?:0|[1-9][0-9]{0,6})$/.test(value) || /[\r\n]/.test(value)) return false;
  const number = Number(value);
  return number >= range[0] && number <= range[1];
}

function validText(value: string, limit: number): boolean {
  if (typeof value !== 'string' || /[\r\n]/.test(value)) return false;
  const bytes = Buffer.from(value);
  return bytes.length <= limit && bytes.toString() === value;
}
