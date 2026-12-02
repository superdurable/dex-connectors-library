// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  definitionMaxSends, newMutationBranch, newMutationRetry, newMutationUncertain, newQueryBranch, newQueryRetry,
  type Call, type Failure, type Mutation, type MutationAttempt, type MutationDefinition, type Query, type QueryAttempt,
  type QueryDefinition, type Receipt,
} from '@superdurable/connectors-sdk';
import { CheckpointError, DispatchNotAllowedError, InsufficientTimeError, newFence } from '@superdurable/connectors-sdk/singledispatch';
import { XMLParser, XMLValidator } from 'fast-xml-parser';
import type { AmazonSNSClient, Exchange } from './client.js';
import * as contracts from './generated/definitions.js';
import type {
  CreateTopicInput, ListSubscriptionsByTopicInput, ListSubscriptionsInput, PublishedMessage, PublishMessageInput,
  SetSubscriptionAttributeInput, SetTopicAttributeInput, SubscribeEndpointInput, SubscriptionARNInput,
  SubscriptionAttributes, SubscriptionIdentity, SubscriptionPage, TopicARNInput, TopicAttributes, TopicIdentity,
} from './generated/models.js';

type Node = Record<string, unknown>;
type Parse<T> = (root: Node) => T;
type Parameters = Record<string, string>;
type Kind = Failure['kind'];
type WriteResult = TopicIdentity | SubscriptionIdentity | PublishedMessage;

const topicResource = 'arn:aws(?:-us-gov|-cn)?:sns:[a-z0-9-]+:[0-9]{12}:[A-Za-z0-9_-]{1,256}(?:\\.fifo)?';
const topic = new RegExp('^' + topicResource + '(?![\\s\\S])');
const subscription = new RegExp('^' + topicResource + ':[A-Za-z0-9-]+(?![\\s\\S])');
const token = /^[A-Za-z0-9+/=._-]{0,4096}(?![\s\S])/;
const namespaces = new Set(['https://sns.amazonaws.com/doc/2010-03-31/', 'http://sns.amazonaws.com/doc/2010-03-31/']);
const refusals = new Set([400, 401, 403, 404, 411, 413, 414, 415, 422]);
const parser = new XMLParser({ ignoreAttributes: false, parseTagValue: false, trimValues: false });

abstract class SNSMutation<Input, Output> implements Mutation<Input, Output> {
  protected abstract readonly contract: MutationDefinition;
  /** Bind the provider client. */
  constructor(protected readonly client: AmazonSNSClient) {}
  /** Return the generated mutation contract. */
  definition(): MutationDefinition { return this.contract; }
  /** Identify repeated attempts of this Dex Step execution. */
  idempotencyKey(callID: string): string { return callID; }
  /** Execute the operation against the configured SNS endpoint. */
  abstract invoke(call: Call, input: Input): Promise<MutationAttempt<Output>>;
}

abstract class SNSQuery<Input, Output> implements Query<Input, Output> {
  protected abstract readonly contract: QueryDefinition;
  /** Bind the provider client. */
  constructor(protected readonly client: AmazonSNSClient) {}
  /** Return the generated query contract. */
  definition(): QueryDefinition { return this.contract; }
  /** Execute the operation against the configured SNS endpoint. */
  abstract invoke(call: Call, input: Input): Promise<QueryAttempt<Output>>;
}

/** Create a standard SNS topic or return the topic with the same name. */
export class CreateTopicOperation extends SNSMutation<CreateTopicInput, TopicIdentity> {
  protected readonly contract = contracts.CreateTopicDefinition;
  /** Return the created or existing ARN. */
  async invoke(call: Call, input: CreateTopicInput): Promise<MutationAttempt<TopicIdentity>> {
    const empty = { topicARN: '' };
    if (!/^[A-Za-z0-9_-]{1,256}(?![\s\S])/.test(input.name))
      return mutationDefect(call, empty, 'SNS topic name is invalid');
    return safeWrite(this.client, call, 'CreateTopic', { Name: input.name }, 'created', empty, root => {
      const topicARN = text(child(root, 'CreateTopicResult'), 'TopicArn');
      if (!topic.test(topicARN)) throw new TypeError('SNS create-topic response was invalid');
      return { topicARN };
    });
  }
}

/** Delete a topic and its subscriptions by ARN. */
export class DeleteTopicOperation extends SNSMutation<TopicARNInput, TopicIdentity> {
  protected readonly contract = contracts.DeleteTopicDefinition;
  /** Treat an already deleted topic as success. */
  async invoke(call: Call, input: TopicARNInput): Promise<MutationAttempt<TopicIdentity>> {
    const empty = { topicARN: '' };
    if (!topic.test(input.topicARN)) return mutationDefect(call, empty, 'SNS topic ARN is invalid');
    const value = { topicARN: input.topicARN };
    return safeWrite(this.client, call, 'DeleteTopic', { TopicArn: input.topicARN }, 'deleted', empty, () => value, value);
  }
}

/** Replace a supported SNS topic attribute. */
export class SetTopicAttributeOperation extends SNSMutation<SetTopicAttributeInput, TopicIdentity> {
  protected readonly contract = contracts.SetTopicAttributeDefinition;
  /** Return the ARN after an absolute replacement. */
  async invoke(call: Call, input: SetTopicAttributeInput): Promise<MutationAttempt<TopicIdentity>> {
    const empty = { topicARN: '' };
    const { attributeName, attributeValue, topicARN } = input;
    if (!topic.test(topicARN) || !attributeValue || size(attributeValue) > 1024 || /[\r\n]/.test(attributeValue) ||
      !['DisplayName', 'TracingConfig', 'MaximumMessageSize'].includes(attributeName))
      return mutationDefect(call, empty, 'SNS topic attribute input is invalid');
    if (attributeName === 'TracingConfig' && !['Active', 'PassThrough'].includes(attributeValue))
      return mutationDefect(call, empty, 'SNS tracing configuration is invalid');
    if (attributeName === 'MaximumMessageSize' &&
      (!/^[+-]?[0-9]+(?![\s\S])/.test(attributeValue) || Number(attributeValue) < 1024 || Number(attributeValue) > 1048576))
      return mutationDefect(call, empty, 'SNS maximum message size is invalid');
    const parameters = { TopicArn: topicARN, AttributeName: attributeName, AttributeValue: attributeValue };
    return safeWrite(this.client, call, 'SetTopicAttributes', parameters, 'updated', empty, () => ({ topicARN }));
  }
}

/** Read non-secret attributes for one SNS topic. */
export class GetTopicAttributesOperation extends SNSQuery<TopicARNInput, TopicAttributes> {
  protected readonly contract = contracts.GetTopicAttributesDefinition;
  /** Return attributes or select missing if the topic has been deleted. */
  async invoke(call: Call, input: TopicARNInput): Promise<QueryAttempt<TopicAttributes>> {
    const empty: TopicAttributes = { topicARN: '', attributes: {} };
    if (!topic.test(input.topicARN)) return queryDefect(call, empty, 'SNS topic ARN is invalid');
    return read(this.client, call, 'GetTopicAttributes', { TopicArn: input.topicARN }, 'found', empty, root => ({
      topicARN: input.topicARN, attributes: readAttributes(root, 'GetTopicAttributes', 'topic', 128),
    }), true);
  }
}

/** List one bounded page of subscriptions for a topic. */
export class ListSubscriptionsByTopicOperation extends SNSQuery<ListSubscriptionsByTopicInput, SubscriptionPage> {
  protected readonly contract = contracts.ListSubscriptionsByTopicDefinition;
  /** Return the current page and its continuation token. */
  async invoke(call: Call, input: ListSubscriptionsByTopicInput): Promise<QueryAttempt<SubscriptionPage>> {
    const empty: SubscriptionPage = { subscriptions: [] };
    if (!topic.test(input.topicARN) || !token.test(input.nextToken ?? ''))
      return queryDefect(call, empty, 'SNS topic ARN or page token is invalid');
    const parameters: Parameters = { TopicArn: input.topicARN };
    if (input.nextToken) parameters.NextToken = input.nextToken;
    return read(this.client, call, 'ListSubscriptionsByTopic', parameters, 'page', empty,
      root => readPage(root, 'ListSubscriptionsByTopic'));
  }
}

/** List one bounded page of account subscriptions. */
export class ListSubscriptionsOperation extends SNSQuery<ListSubscriptionsInput, SubscriptionPage> {
  protected readonly contract = contracts.ListSubscriptionsDefinition;
  /** Return the current page and its continuation token. */
  async invoke(call: Call, input: ListSubscriptionsInput): Promise<QueryAttempt<SubscriptionPage>> {
    const empty: SubscriptionPage = { subscriptions: [] };
    if (!token.test(input.nextToken ?? '')) return queryDefect(call, empty, 'SNS page token is invalid');
    const parameters: Parameters = input.nextToken ? { NextToken: input.nextToken } : {};
    return read(this.client, call, 'ListSubscriptions', parameters, 'page', empty, root => readPage(root, 'ListSubscriptions'));
  }
}

/** Read non-secret SNS subscription attributes. */
export class GetSubscriptionAttributesOperation extends SNSQuery<SubscriptionARNInput, SubscriptionAttributes> {
  protected readonly contract = contracts.GetSubscriptionAttributesDefinition;
  /** Return attributes or select missing if the subscription has been deleted. */
  async invoke(call: Call, input: SubscriptionARNInput): Promise<QueryAttempt<SubscriptionAttributes>> {
    const empty: SubscriptionAttributes = { subscriptionARN: '', attributes: {} };
    if (!subscription.test(input.subscriptionARN)) return queryDefect(call, empty, 'SNS subscription ARN is invalid');
    return read(this.client, call, 'GetSubscriptionAttributes', { SubscriptionArn: input.subscriptionARN }, 'found', empty, root => ({
      subscriptionARN: input.subscriptionARN, attributes: readAttributes(root, 'GetSubscriptionAttributes', 'subscription', 64),
    }), true);
  }
}

/** Replace one supported subscription delivery or filter setting. */
export class SetSubscriptionAttributeOperation extends SNSMutation<SetSubscriptionAttributeInput, SubscriptionIdentity> {
  protected readonly contract = contracts.SetSubscriptionAttributeDefinition;
  /** Return the subscription ARN after replacing the attribute. */
  async invoke(call: Call, input: SetSubscriptionAttributeInput): Promise<MutationAttempt<SubscriptionIdentity>> {
    const empty = { subscriptionARN: '' };
    const { attributeName, attributeValue, subscriptionARN } = input;
    if (!subscription.test(subscriptionARN) || !attributeValue || size(attributeValue) > (1 << 20) ||
      !['RawMessageDelivery', 'FilterPolicy', 'FilterPolicyScope'].includes(attributeName))
      return mutationDefect(call, empty, 'SNS subscription ARN, attribute, or value is invalid');
    if (attributeName === 'RawMessageDelivery' && !['true', 'false'].includes(attributeValue))
      return mutationDefect(call, empty, 'SNS raw delivery must be true or false');
    if (attributeName === 'FilterPolicyScope' && !['MessageAttributes', 'MessageBody'].includes(attributeValue))
      return mutationDefect(call, empty, 'SNS filter scope is invalid');
    const parameters = { SubscriptionArn: subscriptionARN, AttributeName: attributeName, AttributeValue: attributeValue };
    return safeWrite(this.client, call, 'SetSubscriptionAttributes', parameters, 'updated', empty, () => ({ subscriptionARN }));
  }
}

/** Remove an SNS subscription. */
export class UnsubscribeEndpointOperation extends SNSMutation<SubscriptionARNInput, SubscriptionIdentity> {
  protected readonly contract = contracts.UnsubscribeEndpointDefinition;
  /** Treat an already deleted subscription as success. */
  async invoke(call: Call, input: SubscriptionARNInput): Promise<MutationAttempt<SubscriptionIdentity>> {
    const empty = { subscriptionARN: '' };
    if (!subscription.test(input.subscriptionARN)) return mutationDefect(call, empty, 'SNS subscription ARN is invalid');
    const value = { subscriptionARN: input.subscriptionARN };
    return safeWrite(this.client, call, 'Unsubscribe', { SubscriptionArn: input.subscriptionARN }, 'unsubscribed', empty, () => value, value);
  }
}

/** Publish using a bounded dispatch fence. Unknown attempts can duplicate delivery. */
export class PublishMessageOperation extends SNSMutation<PublishMessageInput, PublishedMessage> {
  protected readonly contract = contracts.PublishMessageDefinition;
  /** Send one message and return its provider ID when acknowledged. */
  async invoke(call: Call, input: PublishMessageInput): Promise<MutationAttempt<PublishedMessage>> {
    const empty = { messageID: '' };
    const subject = input.subject ?? '';
    if (!topic.test(input.topicARN) || !input.message || size(input.message) > 256 * 1024 ||
      hasUnpairedSurrogate(input.message) || hasUnpairedSurrogate(subject) || [...subject].length > 100)
      return mutationDefect(call, empty, 'SNS topic, message, or subject is invalid');
    const parameters: Parameters = { TopicArn: input.topicARN, Message: input.message };
    if (subject) parameters.Subject = subject;
    return limitedWrite(this.client, call, this.contract, 'Publish', parameters, 'published', empty, root => {
      const messageID = text(child(root, 'PublishResult'), 'MessageId');
      if (!messageID || size(messageID) > 512) throw new TypeError('SNS publish response has no usable message ID');
      return { messageID };
    });
  }
}

/** Subscribe an HTTPS, email, SQS, or Lambda endpoint with bounded dispatch. */
export class SubscribeEndpointOperation extends SNSMutation<SubscribeEndpointInput, SubscriptionIdentity> {
  protected readonly contract = contracts.SubscribeEndpointDefinition;
  /** Return the ARN acknowledged by SNS or surface an uncertain result at the send cap. */
  async invoke(call: Call, input: SubscribeEndpointInput): Promise<MutationAttempt<SubscriptionIdentity>> {
    const empty: SubscriptionIdentity = { subscriptionARN: '' };
    const { topicARN, protocol, endpoint } = input;
    if (!topic.test(topicARN) || !validEndpoint(protocol, endpoint))
      return mutationDefect(call, empty, 'SNS topic, protocol, or endpoint is invalid');
    const parameters = { TopicArn: topicARN, Protocol: protocol, Endpoint: endpoint, ReturnSubscriptionArn: 'true' };
    return limitedWrite(this.client, call, this.contract, 'Subscribe', parameters, 'subscribed', empty, root => {
      const subscriptionARN = text(child(root, 'SubscribeResult'), 'SubscriptionArn');
      if (!subscription.test(subscriptionARN)) throw new TypeError('SNS subscription response has no usable ARN');
      return { subscriptionARN, topicARN, protocol, endpoint };
    });
  }
}

async function read<T>(client: AmazonSNSClient, call: Call, action: string, parameters: Parameters, branch: string,
  empty: T, parse: Parse<T>, hasMissingBranch = false): Promise<QueryAttempt<T>> {
  const response = await client.request(call, action, parameters);
  if (response.error === 'credential')
    return newQueryBranch('defect', empty, {}, failure(call, 'AUTHENTICATION', 'SNS credentials are unavailable'));
  if (response.error === 'request')
    return newQueryRetry(failure(call, 'TRANSPORT', 'SNS subscription request failed'));
  if (response.status === 429 || response.status === 408 || response.status >= 500)
    return newQueryRetry(failure(call, retryKind(response.status, true), 'SNS subscription request is temporarily unavailable'), response.retryAfterMs);
  if (hasMissingBranch && response.status === 404) return newQueryBranch('missing', empty);
  if (response.status !== 200)
    return newQueryBranch('providerRejected', empty, {}, failure(call, 'PROVIDER_REJECTION', 'SNS rejected subscription request'));
  if (response.error === 'tooLarge')
    return newQueryBranch('invalidResponse', empty, {}, failure(call, 'RESPONSE_TOO_LARGE', 'SNS subscription response was too large'));
  if (response.error) return newQueryRetry(failure(call, 'TRANSPORT', 'SNS subscription response was interrupted'));
  try { return newQueryBranch(branch, parse(document(response.body, action))); }
  catch { return newQueryBranch('invalidResponse', empty, {}, failure(call, 'PROTOCOL', 'SNS returned invalid XML')); }
}

async function safeWrite<T extends WriteResult>(client: AmazonSNSClient, call: Call, action: string, parameters: Parameters,
  branch: string, empty: T, parse: Parse<T>, alreadyMissing?: NoInfer<T>): Promise<MutationAttempt<T>> {
  const response = await client.request(call, action, parameters);
  const isTopic = action.endsWith('Topic') || action.endsWith('TopicAttributes');
  const noun = isTopic ? 'topic' : 'subscription';
  const attempt = call.context.attempt ?? 1;
  if (response.error === 'credential') {
    if (isTopic && attempt > 1)
      return newMutationRetry(failure(call, 'AUTHENTICATION', 'SNS credentials became unavailable after an earlier send'));
    const message = isTopic ? 'SNS credentials are unavailable or invalid' : 'SNS credentials are unavailable';
    return newMutationBranch('defect', empty, {}, failure(call, 'AUTHENTICATION', message));
  }
  if (response.status === 404 && !response.error && alreadyMissing !== undefined)
    return newMutationBranch(branch, alreadyMissing, receipt(call, alreadyMissing));
  if (response.status === 408 || response.status === 429 || response.status >= 500 || response.error)
    return newMutationRetry(failure(call, retryKind(response.status), `SNS ${noun} request should be retried`), response.retryAfterMs);
  if (response.status !== 200) {
    if (attempt === 1 && definiteRefusal(response))
      return newMutationBranch('providerRejected', empty, {}, failure(call, 'PROVIDER_REJECTION', `SNS rejected the ${noun} request`));
    return newMutationRetry(failure(call, 'TRANSPORT', `SNS ${noun} write outcome is unknown`));
  }
  try {
    const value = parse(document(response.body, action));
    return newMutationBranch(branch, value, receipt(call, value));
  } catch {
    return newMutationRetry(failure(call, 'PROTOCOL', `SNS ${noun} write response was invalid`));
  }
}

async function limitedWrite<T extends WriteResult>(client: AmazonSNSClient, call: Call, contract: MutationDefinition,
  action: 'Publish' | 'Subscribe', parameters: Parameters, branch: string, empty: T, parse: Parse<T>): Promise<MutationAttempt<T>> {
  const noun = action === 'Publish' ? 'publish' : 'subscription';
  const maxSends = call.maxSendsOverride ?? definitionMaxSends(contract);
  let fence: ReturnType<typeof newFence>;
  try { fence = newFence(call, contract.stepDefaults.executeMethodTimeoutMs!, { maxSends }); }
  catch { return newMutationBranch('defect', empty, {}, failure(call, 'LOCAL_DEFECT', `SNS ${noun} fence could not be initialized`)); }

  const retryCheckpoint = (message: string) => newMutationRetry<T>(failure(call, 'AVAILABILITY', message));
  const decision = await fence.decide();
  if (decision.kind === 'failClosed') return retryCheckpoint(`SNS ${noun} checkpoint is unavailable`);
  if (decision.kind === 'readBackRequired')
    return newMutationUncertain(empty, failure(call, 'TRANSPORT', `SNS ${noun} outcome could not be confirmed`));
  const priorSends = decision.priorSendUpperBound ?? 0;
  const unknown = (kind: Kind, message: string) => priorSends + 1 >= maxSends
    ? newMutationUncertain(empty, failure(call, kind, message))
    : newMutationRetry<T>(failure(call, kind, message));

  const credentials = await client.resolveSigningCredentials(call);
  if (!credentials) {
    try { await fence.recordNotSent(); }
    catch (error) {
      if (!(error instanceof DispatchNotAllowedError)) return retryCheckpoint('SNS unsent checkpoint could not be recorded');
    }
    if (priorSends)
      return newMutationRetry(failure(call, 'AUTHENTICATION', 'SNS credentials are unavailable after an earlier send'));
    return newMutationBranch('defect', empty, {}, failure(call, 'AUTHENTICATION', 'SNS credentials are unavailable'));
  }
  let response: Exchange;
  try { response = await fence.dispatch(signal => client.request(call, action, parameters, signal, credentials)); }
  catch (error) {
    if (error instanceof CheckpointError || error instanceof DispatchNotAllowedError || error instanceof InsufficientTimeError)
      return retryCheckpoint(`SNS ${noun} dispatch checkpoint is unavailable`);
    return unknown('TRANSPORT', `SNS ${noun} outcome is unknown`);
  }
  if (response.status === 429 || response.status === 503) {
    try { await fence.recordCanResend(); }
    catch { return retryCheckpoint('SNS resend checkpoint could not be recorded'); }
    return newMutationRetry(failure(call, retryKind(response.status), `SNS asked the connector to retry ${noun}`), response.retryAfterMs);
  }
  if (action === 'Subscribe' && response.error === 'credential')
    return unknown('PROTOCOL', 'SNS subscription response repeated a credential');
  if (response.error || response.status === 408 || response.status >= 500)
    return unknown('TRANSPORT', `SNS ${noun} outcome is unknown`);
  if (response.status !== 200) {
    if (priorSends || !definiteRefusal(response)) return unknown('TRANSPORT', `SNS ${noun} response is inconclusive`);
    try { await fence.recordCanResend(); }
    catch { return retryCheckpoint('SNS refusal checkpoint is unavailable'); }
    const message = action === 'Publish' ? 'SNS rejected the message' : 'SNS rejected the subscription';
    return newMutationBranch('providerRejected', empty, {}, failure(call, 'PROVIDER_REJECTION', message));
  }
  try {
    const value = parse(document(response.body, action));
    return newMutationBranch(branch, value, receipt(call, value));
  } catch {
    return unknown('PROTOCOL', `SNS ${noun} response has no usable identifier`);
  }
}

function parseXML(body: Uint8Array): Node {
  const xml = new TextDecoder('utf-8', { fatal: true }).decode(body);
  if (/<!DOCTYPE/i.test(xml) || XMLValidator.validate(xml) !== true) throw new TypeError('SNS returned invalid XML');
  return node(parser.parse(xml));
}

function document(body: Uint8Array, action: string): Node {
  const rootName = action + 'Response';
  const parsed = parseXML(body);
  const key = Object.keys(parsed).find(name => localName(name) === rootName);
  if (!key) throw new TypeError('SNS returned invalid XML');
  const root = node(parsed[key]);
  const prefix = key.includes(':') ? ':' + key.split(':')[0] : '';
  if (!namespaces.has(text(root, '@_xmlns' + prefix))) throw new TypeError('SNS returned invalid XML');
  return root;
}

function localName(name: string): string { return name.startsWith('@_') ? name : name.split(':').at(-1)!; }

function node(value: unknown): Node {
  return typeof value === 'object' && value !== null && !Array.isArray(value) ? value as Node : {};
}

function property(parent: Node, name: string): unknown {
  const key = Object.keys(parent).find(candidate => localName(candidate) === name);
  return key === undefined ? undefined : parent[key];
}

function child(parent: Node, name: string): Node { return node(property(parent, name)); }

function text(parent: Node, name: string): string {
  const value = property(parent, name);
  if (typeof value === 'string') return value;
  const content = node(value)['#text'];
  return typeof content === 'string' ? content : '';
}

function children(parent: Node, name: string): Node[] {
  const value = property(parent, name);
  return value === undefined ? [] : (Array.isArray(value) ? value : [value]).map(node);
}

function readAttributes(root: Node, action: string, resource: string, limit: number): Record<string, string> {
  const result = property(root, action + 'Result');
  const entries = children(child(node(result), 'Attributes'), 'entry');
  if (result === undefined || entries.length > limit) throw new TypeError(`SNS returned invalid ${resource} attribute XML`);
  return Object.fromEntries(entries.map(entry => {
    const key = text(entry, 'key');
    const value = text(entry, 'value');
    if (!key || size(key) > 128 || size(value) > (1 << 20) || /[\r\n]/.test(key))
      throw new TypeError(`SNS returned invalid ${resource} attributes`);
    return [key, value];
  }));
}

function readPage(root: Node, action: string): SubscriptionPage {
  const result = child(root, action + 'Result');
  const nextToken = text(result, 'NextToken');
  const members = children(child(result, 'Subscriptions'), 'member');
  if (members.length > 100 || !token.test(nextToken)) throw new TypeError('SNS returned invalid subscription page');
  const subscriptions = members.map(member => {
    const subscriptionARN = text(member, 'SubscriptionArn');
    const topicARN = text(member, 'TopicArn');
    const protocol = text(member, 'Protocol');
    const endpoint = text(member, 'Endpoint');
    const owner = text(member, 'Owner');
    if ((subscriptionARN !== 'PendingConfirmation' && !subscription.test(subscriptionARN)) ||
      !topic.test(topicARN) || !protocol || !endpoint || size(owner) !== 12)
      throw new TypeError('SNS returned invalid subscription metadata');
    return { subscriptionARN, topicARN, protocol, endpoint, owner };
  });
  return { subscriptions, ...(nextToken ? { nextToken } : {}) };
}

function validEndpoint(protocol: string, endpoint: string): boolean {
  if (!endpoint || size(endpoint) > 2048 || /[\r\n]/.test(endpoint) || hasUnpairedSurrogate(endpoint)) return false;
  if (protocol === 'https') {
    if (!endpoint.startsWith('https://') || /%(?![0-9a-f]{2})/i.test(endpoint)) return false;
    const authority = endpoint.slice('https://'.length).split(/[/?#]/, 1)[0] ?? '';
    if (!authority || [...authority].some(character => character.charCodeAt(0) <= 32) || authority.includes('@')) return false;
    try {
      const url = new URL(endpoint);
      return Boolean(url.host && !url.username && !url.password && !url.search && !url.hash);
    } catch { return false; }
  }
  if (protocol === 'email') return /^[^\t\n\f\r @]+@[^\t\n\f\r @]+\.[^\t\n\f\r @]+(?![\s\S])/.test(endpoint);
  const match = /^arn:aws(?:-us-gov|-cn)?:(sqs|lambda):[a-z0-9-]+:[0-9]{12}:[A-Za-z0-9_./:-]+(?![\s\S])/.exec(endpoint);
  return Boolean(match && match[1] === protocol);
}

function definiteRefusal(response: Exchange): boolean {
  if (!refusals.has(response.status)) return false;
  try {
    return Boolean(text(child(child(parseXML(response.body), 'ErrorResponse'), 'Error'), 'Code'));
  } catch { return false; }
}

function hasUnpairedSurrogate(value: string): boolean { return /[\uD800-\uDFFF]/u.test(value); }

function size(value: string): number { return Buffer.byteLength(value); }

function retryKind(status: number, timeoutIsAvailability = false): Kind {
  if (status === 429) return 'RATE_LIMIT';
  return status >= 500 || (status === 408 && timeoutIsAvailability) ? 'AVAILABILITY' : 'TRANSPORT';
}

function failure(call: Call, kind: Kind, message: string): Failure {
  return { provider: 'amazon-sns', operation: call.operation.operationId, kind, message };
}

function receipt(call: Call, result: WriteResult): Partial<Receipt> {
  const providerObjectId = 'subscriptionARN' in result ? result.subscriptionARN :
    'messageID' in result ? result.messageID : result.topicARN;
  return { callId: call.id, ...(call.idempotencyKey ? { idempotencyKey: call.idempotencyKey } : {}), provider: 'amazon-sns', providerObjectId };
}

function queryDefect<T>(call: Call, empty: T, message: string): QueryAttempt<T> {
  return newQueryBranch('defect', empty, {}, failure(call, 'VALIDATION', message));
}

function mutationDefect<T>(call: Call, empty: T, message: string): MutationAttempt<T> {
  return newMutationBranch('defect', empty, {}, failure(call, 'VALIDATION', message));
}
