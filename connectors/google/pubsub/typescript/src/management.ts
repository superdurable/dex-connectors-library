// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition,
  type Query, type QueryAttempt, type QueryDefinition,
} from '@superdurable/connectors-sdk';
import { encodeQueryValues } from '@superdurable/connectors-sdk/providerhttp';
import { newFence } from '@superdurable/connectors-sdk/singledispatch';
import type { PubSubClient, PubSubExchange } from './client.js';
import * as definitions from './generated/definitions.js';
import type * as models from './generated/models.js';

type Document = Record<string, unknown>;
type Decode<Output> = (value: Document) => Output;
const topicName = /^projects\/[A-Za-z0-9][A-Za-z0-9:._~-]{0,255}\/topics\/[A-Za-z][A-Za-z0-9._~+%-]{2,254}$/;
const subscriptionName = /^projects\/[A-Za-z0-9][A-Za-z0-9:._~-]{0,255}\/subscriptions\/[A-Za-z][A-Za-z0-9._~+%-]{2,254}$/;
const projectID = /^[A-Za-z0-9][A-Za-z0-9:._~-]{0,255}$/;
const emptyTopic: models.Topic = { name: '' };
const emptySubscription: models.Subscription = { name: '', topic: '' };

abstract class PubSubQuery {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the authenticated Pub/Sub client. */
  constructor(protected readonly client: PubSubClient) {}
  /** Return the generated Query contract. */
  definition(): QueryDefinition { return this.contract; }
}

abstract class PubSubMutation {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the authenticated Pub/Sub client. */
  constructor(protected readonly client: PubSubClient) {}
  /** Return the generated Mutation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Use the stable call ID as the logical key. */
  idempotencyKey(callID: string): string { return callID; }
}

/** Read one topic by resource name. */
export class GetTopicOperation extends PubSubQuery implements Query<models.GetTopicInput, models.Topic> {
  protected readonly contract = definitions.GetTopicDefinition;
  /** Fetch the topic and its optional labels. */
  async invoke(call: Call, input: models.GetTopicInput): Promise<QueryAttempt<models.Topic>> {
    if (!validName(input.name, topicName)) return queryBranch('defect', emptyTopic, 'VALIDATION');
    const exchange = await this.client.get(call, '/v1/' + input.name);
    return queryResult(exchange, emptyTopic, 'found', value => decodeTopic(value, input.name), true);
  }
}

/** Read one pull subscription by resource name. */
export class GetSubscriptionOperation extends PubSubQuery implements Query<models.GetSubscriptionInput, models.Subscription> {
  protected readonly contract = definitions.GetSubscriptionDefinition;
  /** Fetch the subscription and its settings. */
  async invoke(call: Call, input: models.GetSubscriptionInput): Promise<QueryAttempt<models.Subscription>> {
    if (!validName(input.name, subscriptionName)) return queryBranch('defect', emptySubscription, 'VALIDATION');
    const exchange = await this.client.get(call, '/v1/' + input.name);
    return queryResult(exchange, emptySubscription, 'found', value => decodeSubscription(value, input.name), true);
  }
}

/** Read one page of pull subscriptions. */
export class ListSubscriptionsOperation extends PubSubQuery implements Query<models.ListSubscriptionsInput, models.SubscriptionsPage> {
  protected readonly contract = definitions.ListSubscriptionsDefinition;
  /** Return the subscription page and the provider cursor. */
  async invoke(call: Call, input: models.ListSubscriptionsInput): Promise<QueryAttempt<models.SubscriptionsPage>> {
    const empty: models.SubscriptionsPage = { subscriptions: [] };
    const size = input.pageSize ?? 0, token = input.pageToken ?? '';
    if (!validName(input.projectId, projectID) || !Number.isInteger(size) || size < 0 || size > 100 ||
        typeof token !== 'string' || Buffer.byteLength(token) > 2048)
      return queryBranch('defect', empty, 'VALIDATION');
    const parameters: Record<string, string[]> = {};
    if (size) parameters.pageSize = [String(size)];
    if (token) parameters.pageToken = [token];
    const query = encodeQueryValues(parameters);
    const exchange = await this.client.get(call, '/v1/projects/' + input.projectId + '/subscriptions' + (query ? '?' + query : ''));
    return queryResult(exchange, empty, 'listed', decodeSubscriptionsPage);
  }
}

/** Create a topic at a stable name. */
export class CreateTopicOperation extends PubSubMutation implements Mutation<models.CreateTopicInput, models.Topic> {
  protected readonly contract = definitions.CreateTopicDefinition;
  /** Confirm an existing topic only when the requested labels match. */
  async invoke(call: Call, input: models.CreateTopicInput): Promise<MutationAttempt<models.Topic>> {
    if (!validName(input.name, topicName) || !validLabels(input.labels)) return mutationBranch('defect', emptyTopic, 'VALIDATION');
    return createResource(this.client, call, input.name, labelsField(input.labels), emptyTopic,
      value => decodeTopic(value, input.name), value => sameLabels(input.labels, value.labels));
  }
}

/** Create a pull subscription at a stable name. */
export class CreateSubscriptionOperation extends PubSubMutation implements Mutation<models.CreateSubscriptionInput, models.Subscription> {
  protected readonly contract = definitions.CreateSubscriptionDefinition;
  /** Confirm an existing subscription when its requested settings match. */
  async invoke(call: Call, input: models.CreateSubscriptionInput): Promise<MutationAttempt<models.Subscription>> {
    const deadline = input.ackDeadlineSeconds ?? 0;
    if (!validName(input.name, subscriptionName) || !validName(input.topic, topicName) ||
        !validDeadline(deadline) || !validLabels(input.labels)) return mutationBranch('defect', emptySubscription, 'VALIDATION');
    const payload = { topic: input.topic, ...labelsField(input.labels), ...(deadline ? { ackDeadlineSeconds: deadline } : {}) };
    function decode(value: Document): models.Subscription {
      const subscription = decodeSubscription(value, input.name);
      if (subscription.topic !== input.topic) throw new TypeError('unexpected subscription topic');
      return subscription;
    }
    function matches(value: models.Subscription): boolean {
      return sameLabels(input.labels, value.labels) && (!deadline || value.ackDeadlineSeconds === deadline);
    }
    return createResource(this.client, call, input.name, payload, emptySubscription, decode, matches);
  }
}

/** Replace the complete set of topic labels. */
export class UpdateTopicLabelsOperation extends PubSubMutation implements Mutation<models.UpdateTopicLabelsInput, models.Topic> {
  protected readonly contract = definitions.UpdateTopicLabelsDefinition;
  /** Clear the labels when the caller supplies an empty map. */
  async invoke(call: Call, input: models.UpdateTopicLabelsInput): Promise<MutationAttempt<models.Topic>> {
    if (!validName(input.name, topicName) || !input.labels || !validLabels(input.labels))
      return mutationBranch('defect', emptyTopic, 'VALIDATION');
    const payload = { topic: { name: input.name, ...labelsField(input.labels) }, updateMask: 'labels' };
    const exchange = await this.client.request(call, 'PATCH', '/v1/' + input.name, payload);
    return updateResult(exchange, call, input.name, input.labels, emptyTopic, value => decodeTopic(value, input.name));
  }
}

/** Replace the complete set of subscription labels. */
export class UpdateSubscriptionLabelsOperation extends PubSubMutation implements Mutation<models.UpdateSubscriptionLabelsInput, models.Subscription> {
  protected readonly contract = definitions.UpdateSubscriptionLabelsDefinition;
  /** Clear the labels when the caller supplies an empty map. */
  async invoke(call: Call, input: models.UpdateSubscriptionLabelsInput): Promise<MutationAttempt<models.Subscription>> {
    if (!validName(input.name, subscriptionName) || !input.labels || !validLabels(input.labels))
      return mutationBranch('defect', emptySubscription, 'VALIDATION');
    const payload = { subscription: { name: input.name, topic: '', ...labelsField(input.labels) }, updateMask: 'labels' };
    const exchange = await this.client.request(call, 'PATCH', '/v1/' + input.name, payload);
    return updateResult(exchange, call, input.name, input.labels, emptySubscription, value => decodeSubscription(value, input.name));
  }
}

/** Delete a topic by resource name. */
export class DeleteTopicOperation extends PubSubMutation implements Mutation<models.DeleteTopicInput, models.DeletedTopic> {
  protected readonly contract = definitions.DeleteTopicDefinition;
  /** Confirm the requested resource is absent. */
  async invoke(call: Call, input: models.DeleteTopicInput): Promise<MutationAttempt<models.DeletedTopic>> {
    if (!validName(input.name, topicName)) return mutationBranch('defect', emptyTopic, 'VALIDATION');
    const exchange = await this.client.request(call, 'DELETE', '/v1/' + input.name);
    return deleteResult(exchange, call, input.name);
  }
}

/** Delete a pull subscription by resource name. */
export class DeleteSubscriptionOperation extends PubSubMutation implements Mutation<models.DeleteSubscriptionInput, models.DeletedSubscription> {
  protected readonly contract = definitions.DeleteSubscriptionDefinition;
  /** Confirm the requested resource is absent. */
  async invoke(call: Call, input: models.DeleteSubscriptionInput): Promise<MutationAttempt<models.DeletedSubscription>> {
    if (!validName(input.name, subscriptionName)) return mutationBranch('defect', { name: '' }, 'VALIDATION');
    const exchange = await this.client.request(call, 'DELETE', '/v1/' + input.name);
    return deleteResult(exchange, call, input.name);
  }
}

/** Pull a bounded batch of messages from a subscription. */
export class PullMessagesOperation extends PubSubQuery implements Query<models.PullMessagesInput, models.PulledMessages> {
  protected readonly contract = definitions.PullMessagesDefinition;
  /** Return available deliveries and their temporary acknowledgement IDs. */
  async invoke(call: Call, input: models.PullMessagesInput): Promise<QueryAttempt<models.PulledMessages>> {
    const empty: models.PulledMessages = { receivedMessages: [] };
    if (!validName(input.subscription, subscriptionName) || !Number.isInteger(input.maxMessages) ||
        input.maxMessages < 1 || input.maxMessages > 1000)
      return queryBranch('defect', empty, 'VALIDATION');
    const exchange = await this.client.request(call, 'POST', '/v1/' + input.subscription + ':pull', { maxMessages: input.maxMessages });
    return queryResult(exchange, empty, 'pulled', decodePulledMessages, true);
  }
}

/** Acknowledge previously pulled deliveries. */
export class AcknowledgeMessagesOperation extends PubSubMutation implements Mutation<models.AcknowledgeMessagesInput, models.AcknowledgedMessages> {
  protected readonly contract = definitions.AcknowledgeMessagesDefinition;
  /** Confirm acknowledgement of the supplied IDs. */
  async invoke(call: Call, input: models.AcknowledgeMessagesInput): Promise<MutationAttempt<models.AcknowledgedMessages>> {
    const empty = { acknowledgedCount: 0 };
    if (!validName(input.subscription, subscriptionName) || !Array.isArray(input.ackIds) ||
        input.ackIds.length < 1 || input.ackIds.length > 1000 || input.ackIds.some(id => !validString(id, 4096, true)))
      return mutationBranch('defect', empty, 'VALIDATION');
    const exchange = await this.client.request(call, 'POST', '/v1/' + input.subscription + ':acknowledge', { ackIds: input.ackIds });
    const failed = mutationFailure(exchange, empty, true);
    if (failed) return failed;
    if (![200, 204].includes(exchange.status)) return mutationRetry('AVAILABILITY', exchange.retryAfterMs);
    return newMutationBranch('acknowledged', { acknowledgedCount: input.ackIds.length }, receipt(call, input.subscription));
  }
}

/** Publish one message using a durable send limit. */
export class PublishMessageOperation extends PubSubMutation implements Mutation<models.PublishMessageInput, models.PublishedMessage> {
  protected readonly contract = definitions.PublishMessageDefinition;
  /** Return the accepted message ID or report uncertainty at the send cap. */
  async invoke(call: Call, input: models.PublishMessageInput): Promise<MutationAttempt<models.PublishedMessage>> {
    const empty = { messageId: '' };
    if (!validName(input.topic, topicName) || typeof input.text !== 'string' ||
        (!input.text && !Object.keys(input.attributes ?? {}).length) ||
        Buffer.byteLength(input.text) > 1048576 || !validMap(input.attributes, 100, 256, 1024))
      return mutationBranch('defect', empty, 'VALIDATION');
    const defaultMaxSends = definitionMaxSends(this.contract);
    const maxSends = call.maxSendsOverride ?? defaultMaxSends;
    let fence: ReturnType<typeof newFence>;
    try { fence = newFence(call, this.contract.stepDefaults.executeMethodTimeoutMs!, { maxSends: defaultMaxSends }); }
    catch { return mutationBranch('defect', empty, 'LOCAL_DEFECT'); }
    const decision = fence.decide();
    if (decision.kind === 'failClosed') return mutationRetry('AVAILABILITY');
    if (decision.marker?.providerId) return published(call, decision.marker.providerId);
    if (decision.kind === 'readBackRequired') return newMutationUncertain(empty, failure('AVAILABILITY'));
    const message = {
      ...(input.text ? { data: Buffer.from(input.text).toString('base64') } : {}),
      ...(input.attributes && Object.keys(input.attributes).length ? { attributes: input.attributes } : {}),
    };
    try {
      const exchange = await fence.dispatch(signal =>
        this.client.request(call, 'POST', '/v1/' + input.topic + ':publish', { messages: [message] }, signal));
      return await publishResult(fence, call, exchange, decision.priorSendUpperBound ?? 0, maxSends);
    } catch { return mutationRetry('AVAILABILITY'); }
  }
}

async function publishResult(
  fence: ReturnType<typeof newFence>, call: Call, exchange: PubSubExchange, priorSends: number, maxSends: number,
): Promise<MutationAttempt<models.PublishedMessage>> {
  const empty = { messageId: '' };
  const { status, retryAfterMs } = exchange;
  if (status === 429 || status === 503) {
    await fence.recordCanResend();
    return mutationRetry(status === 429 ? 'RATE_LIMIT' : 'AVAILABILITY', retryAfterMs);
  }
  const capReached = priorSends + 1 >= maxSends;
  if (exchange.error) {
    const kind = transportKind(exchange);
    if (exchange.provablyNotSent) {
      await fence.recordCanResend();
      if (kind === 'AUTHENTICATION' && !priorSends) return mutationBranch('defect', empty, kind);
      return mutationRetry(kind);
    }
    return capReached ? newMutationUncertain(empty, failure(kind)) : mutationRetry(kind);
  }
  if (status !== 200) {
    if (!priorSends && definiteRefusal(exchange)) {
      await fence.recordCanResend();
      return mutationBranch('providerRejected', empty, 'PROVIDER_REJECTION');
    }
    return capReached ? newMutationUncertain(empty, failure('AVAILABILITY')) : mutationRetry('AVAILABILITY', retryAfterMs);
  }
  const ids = decode(exchange, value => value.messageIds);
  if (!Array.isArray(ids) || ids.length !== 1 || typeof ids[0] !== 'string' || !ids[0])
    return capReached ? newMutationUncertain(empty, failure('PROTOCOL')) : mutationRetry('PROTOCOL');
  try { await fence.recordProviderId(ids[0]); }
  catch { /* The returned message ID already confirms acceptance. */ }
  return published(call, ids[0]);
}

function published(call: Call, messageId: string): MutationAttempt<models.PublishedMessage> {
  return newMutationBranch('published', { messageId }, receipt(call, messageId));
}

async function createResource<Output>(
  client: PubSubClient, call: Call, name: string, payload: Document, empty: Output,
  readOutput: Decode<Output>, matches: (value: Output) => boolean,
): Promise<MutationAttempt<Output>> {
  const path = '/v1/' + name;
  const exchange = await client.request(call, 'PUT', path, payload);
  if (exchange.status === 409 && !exchange.error) {
    const read = await client.get(call, path);
    if (read.error || read.status >= 500) return mutationRetry('AVAILABILITY');
    const value = read.status === 200 ? decode(read, readOutput) : undefined;
    if (value !== undefined && matches(value)) return newMutationBranch('created', value, receipt(call, name));
    return mutationRetry('CONFLICT', exchange.retryAfterMs);
  }
  const failed = mutationFailure(exchange, empty);
  if (failed) return failed;
  if (exchange.status !== 200) return mutationRetry('AVAILABILITY', exchange.retryAfterMs);
  const value = decode(exchange, readOutput);
  if (value === undefined) return mutationRetry('PROTOCOL');
  return newMutationBranch('created', value, receipt(call, name));
}

function updateResult<Output extends models.Topic | models.Subscription>(
  exchange: PubSubExchange, call: Call, name: string, labels: Record<string, string>, empty: Output, readOutput: Decode<Output>,
): MutationAttempt<Output> {
  const failed = mutationFailure(exchange, empty, true);
  if (failed) return failed;
  if (exchange.status !== 200) return mutationRetry('AVAILABILITY', exchange.retryAfterMs);
  const value = decode(exchange, readOutput);
  if (!value || !sameLabels(labels, value.labels)) return mutationRetry('PROTOCOL');
  return newMutationBranch('updated', value, receipt(call, name));
}

function deleteResult(exchange: PubSubExchange, call: Call, name: string): MutationAttempt<{ name: string }> {
  if (!exchange.error && ([200, 204].includes(exchange.status) || (exchange.status === 404 && definiteRefusal(exchange))))
    return newMutationBranch('deleted', { name }, receipt(call, name));
  return mutationFailure(exchange, { name: '' }) ?? mutationRetry('AVAILABILITY', exchange.retryAfterMs);
}

function queryResult<Output>(
  exchange: PubSubExchange, empty: Output, branch: string, readOutput: Decode<Output>, allowNotFound = false,
): QueryAttempt<Output> {
  if (exchange.error) {
    const kind = transportKind(exchange);
    if (kind === 'AUTHENTICATION') return queryBranch('defect', empty, kind);
    if (kind === 'RESPONSE_TOO_LARGE') return queryBranch('invalidResponse', empty, kind);
    return newQueryRetry(failure(kind), 0);
  }
  if (allowNotFound && exchange.status === 404) return queryBranch('notFound', empty, 'NOT_FOUND');
  if (exchange.status === 408 || exchange.status === 429 || exchange.status >= 500)
    return newQueryRetry(failure('AVAILABILITY'), exchange.retryAfterMs);
  if (exchange.status !== 200) return queryBranch('providerRejected', empty, 'PROVIDER_REJECTION');
  const value = decode(exchange, readOutput);
  if (value === undefined) return queryBranch('invalidResponse', empty, 'PROTOCOL');
  return newQueryBranch(branch, value);
}

function mutationFailure<Output>(exchange: PubSubExchange, empty: Output, allowNotFound = false): MutationAttempt<Output> | undefined {
  if (exchange.error) {
    const kind = transportKind(exchange);
    return kind === 'AUTHENTICATION' ? mutationBranch('defect', empty, kind) : mutationRetry(kind);
  }
  if (!definiteRefusal(exchange)) return undefined;
  if (allowNotFound && exchange.status === 404) return mutationBranch('notFound', empty, 'NOT_FOUND');
  return mutationBranch('providerRejected', empty, 'PROVIDER_REJECTION');
}

function definiteRefusal(exchange: PubSubExchange): boolean {
  if (![400, 401, 403, 404, 411, 413, 414, 415, 422].includes(exchange.status)) return false;
  const error = decode(exchange, document => Object.keys(document).length === 1 ? document.error : undefined);
  return isObject(error) && error.code === exchange.status && typeof error.status === 'string' && error.status !== '';
}

function failure(kind: Failure['kind']): Failure {
  return { kind, provider: 'google-pubsub', operation: 'topicManagement', message: 'Pub/Sub request failed: ' + kind };
}

function transportKind(exchange: PubSubExchange): Failure['kind'] {
  if (exchange.error === 'credential') return 'AUTHENTICATION';
  if (exchange.error === 'tooLarge') return 'RESPONSE_TOO_LARGE';
  return 'TRANSPORT';
}

function queryBranch<Output>(branch: string, empty: Output, kind: Failure['kind']): QueryAttempt<Output> {
  return newQueryBranch(branch, empty, {}, failure(kind));
}

function mutationBranch<Output>(branch: string, empty: Output, kind: Failure['kind']): MutationAttempt<Output> {
  return newMutationBranch(branch, empty, {}, failure(kind));
}

function mutationRetry<Output>(kind: Failure['kind'], delay = 0): MutationAttempt<Output> {
  return newMutationRetry(failure(kind), delay);
}

function receipt(call: Call, name: string) {
  return { callId: call.id, provider: 'google-pubsub', providerObjectId: name, observedAt: new Date().toISOString() };
}

function decode<Output>(exchange: PubSubExchange, readOutput: Decode<Output>): Output | undefined {
  try { return readOutput(object(JSON.parse(Buffer.from(exchange.body).toString('utf8')))); }
  catch { return undefined; }
}

function decodeTopic(value: Document, name: string): models.Topic {
  if (value.name !== name) throw new TypeError('unexpected topic name');
  const labels = stringMap(value.labels);
  if (!validLabels(labels)) throw new TypeError('invalid topic labels');
  return { name, ...labelsField(labels) };
}

function decodeSubscription(value: Document, expectedName?: string): models.Subscription {
  const name = string(value.name), topic = string(value.topic);
  const deadline = value.ackDeadlineSeconds ?? 0;
  const labels = stringMap(value.labels);
  if ((expectedName !== undefined && expectedName !== name) || !validName(name, subscriptionName) ||
      (topic !== '_deleted-topic_' && !validName(topic, topicName)) || !validDeadline(deadline) || !validLabels(labels))
    throw new TypeError('invalid subscription');
  return { name, topic, ...(deadline ? { ackDeadlineSeconds: deadline } : {}), ...labelsField(labels) };
}

function decodeSubscriptionsPage(value: Document): models.SubscriptionsPage {
  const nextPageToken = string(value.nextPageToken);
  return { subscriptions: list(value.subscriptions)?.map(entry => decodeSubscription(object(entry))) ?? [],
    ...(nextPageToken ? { nextPageToken } : {}) };
}

function decodePulledMessages(value: Document): models.PulledMessages {
  const receivedMessages = list(value.receivedMessages)?.map(entry => {
    const delivery = object(entry), message = object(delivery.message);
    const ackId = string(delivery.ackId), messageId = string(message.messageId), data = string(message.data);
    const attributes = stringMap(message.attributes);
    if (!ackId || !messageId || (!data && !Object.keys(attributes).length) ||
        (data && !/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(data.replace(/[\r\n]/g, ''))))
      throw new TypeError('invalid message');
    return { ackId, message: { messageId, ...(data ? { data } : {}), ...(Object.keys(attributes).length ? { attributes } : {}) } };
  }) ?? [];
  return { receivedMessages };
}

function isObject(value: unknown): value is Document {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function object(value: unknown): Document {
  if (!isObject(value)) throw new TypeError('expected an object');
  return value;
}

function string(value: unknown): string {
  if (value == null) return '';
  if (typeof value !== 'string') throw new TypeError('expected a string');
  return value;
}

function list(value: unknown): unknown[] | undefined {
  if (value == null) return undefined;
  if (!Array.isArray(value)) throw new TypeError('expected an array');
  return value;
}

function stringMap(value: unknown): Record<string, string> {
  return value == null ? {} : Object.fromEntries(Object.entries(object(value)).map(([key, entry]) => [key, string(entry)]));
}

function validName(value: unknown, pattern: RegExp): value is string {
  return typeof value === 'string' && !/[\r\n]/.test(value) && pattern.test(value);
}

function validString(value: unknown, maximum: number, required = false): value is string {
  return typeof value === 'string' && (!required || value.length > 0) && Buffer.byteLength(value) <= maximum && !/[\r\n]/.test(value);
}

function validMap(value: unknown, maximum: number, maxKey: number, maxValue: number): boolean {
  if (value == null) return true;
  if (!isObject(value)) return false;
  const entries = Object.entries(value);
  return entries.length <= maximum && entries.every(([key, entry]) => validString(key, maxKey, true) && validString(entry, maxValue));
}

function validLabels(value: unknown): boolean {
  return validMap(value, 64, 63, 63);
}

function labelsField(labels?: Record<string, string>): { labels?: Record<string, string> } {
  return labels && Object.keys(labels).length ? { labels } : {};
}

function sameLabels(requested: Record<string, string> = {}, received: Record<string, string> = {}): boolean {
  return Object.keys(requested).length === Object.keys(received).length &&
    Object.entries(received).every(([key, value]) => (Object.hasOwn(requested, key) ? requested[key] : '') === value);
}

function validDeadline(value: unknown): value is number {
  return typeof value === 'number' && Number.isInteger(value) && (value === 0 || (value >= 10 && value <= 600));
}
