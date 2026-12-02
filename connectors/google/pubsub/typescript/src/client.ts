// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, ReauthorizationRequiredError, resolveCredential, type Call, type CredentialProvider, type CredentialRefreshDriver } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { Config, Credentials } from './generated/models.js';
import { PublishMessageOperation, PullMessagesOperation, AcknowledgeMessagesOperation, ListSubscriptionsOperation, GetSubscriptionOperation, CreateSubscriptionOperation, UpdateSubscriptionLabelsOperation, DeleteSubscriptionOperation, GetTopicOperation, CreateTopicOperation, UpdateTopicLabelsOperation, DeleteTopicOperation } from './management.js';
import { ListTopicsOperation } from './operations.js';

/** Injectable PubSub transport and OAuth refresh dependencies. */
export interface PubSubClientOptions {
  /** Provider sender; omitted uses the SDK HTTP transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Refresh driver; omitted uses the manifest declaration. */ refreshDriver?: CredentialRefreshDriver<Credentials>;
  /** Clock used for Retry-After dates. */ now?: () => Date;
}

/** One bounded provider response or a classified local failure. */
export interface PubSubExchange {
  /** HTTP status, or zero before response headers. */ status: number;
  /** Response bytes retained only during this call. */ body: Uint8Array;
  /** Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Positive evidence that no request was sent. */ provablyNotSent?: boolean;
  /** Safe local failure class. */ error?: 'credential' | 'refresh' | 'request' | 'tooLarge';
}

/** PubSub client resolving renewable OAuth credentials for each call. */
export class PubSubClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate settings without contacting PubSub. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: PubSubClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('PubSub configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://pubsub.googleapis.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('PubSub request limits are invalid');
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'PubSub', auth: Authorization, credentialFields: CredentialFields,
    });
    this.sendRequest = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the topic page Query. */ listTopics(): ListTopicsOperation { return new ListTopicsOperation(this); }

  /** Bind the publish message operation. */
  publishMessage(): PublishMessageOperation { return new PublishMessageOperation(this); }

  /** Bind the pull messages operation. */
  pullMessages(): PullMessagesOperation { return new PullMessagesOperation(this); }

  /** Bind the acknowledge messages operation. */
  acknowledgeMessages(): AcknowledgeMessagesOperation { return new AcknowledgeMessagesOperation(this); }

  /** Bind the list subscriptions operation. */
  listSubscriptions(): ListSubscriptionsOperation { return new ListSubscriptionsOperation(this); }

  /** Bind the get subscription operation. */
  getSubscription(): GetSubscriptionOperation { return new GetSubscriptionOperation(this); }

  /** Bind the create subscription operation. */
  createSubscription(): CreateSubscriptionOperation { return new CreateSubscriptionOperation(this); }

  /** Bind the update subscription labels operation. */
  updateSubscriptionLabels(): UpdateSubscriptionLabelsOperation { return new UpdateSubscriptionLabelsOperation(this); }

  /** Bind the delete subscription operation. */
  deleteSubscription(): DeleteSubscriptionOperation { return new DeleteSubscriptionOperation(this); }

  /** Bind the get topic operation. */
  getTopic(): GetTopicOperation { return new GetTopicOperation(this); }

  /** Bind the create topic operation. */
  createTopic(): CreateTopicOperation { return new CreateTopicOperation(this); }

  /** Bind the update topic labels operation. */
  updateTopicLabels(): UpdateTopicLabelsOperation { return new UpdateTopicLabelsOperation(this); }

  /** Bind the delete topic operation. */
  deleteTopic(): DeleteTopicOperation { return new DeleteTopicOperation(this); }

  /** Send one bounded GET with a bearer token held outside Flow state. */
  async get(call: Call, path: string): Promise<PubSubExchange> {
    return this.request(call, 'GET', path);
  }

  /** Send a bounded request with dispatch evidence for retries. */
  async request(call: Call, method: string, path: string, payload?: Record<string, unknown>, signal = call.context.cancellationSignal): Promise<PubSubExchange> {
    let token: string;
    try {
      const resolved = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      token = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
      if (!token || !isHeaderSafeCredential(token)) return { ...failedExchange('credential'), provablyNotSent: true };
    } catch (error) {
      return { ...failedExchange(error instanceof ReauthorizationRequiredError ? 'credential' : 'refresh'), provablyNotSent: true };
    }
    const request: ProviderRequest = {
      url: this.baseURL + path, method, headers: { Accept: 'application/json', Authorization: `Bearer ${token}`,
        ...(payload === undefined ? {} : { 'Content-Type': 'application/json' }) },
      ...(payload === undefined ? {} : { body: Buffer.from(JSON.stringify(payload)) }),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { ...failedExchange('tooLarge'), status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()) };
      if (error instanceof ProviderTransportError) return { ...failedExchange('request'), status: error.status ?? 0,
        retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()), provablyNotSent: error.isProvablyNotSent };
      return failedExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (Buffer.from(response.body).includes(token)) return { ...failedExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

function failedExchange(error: NonNullable<PubSubExchange['error']>): PubSubExchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(value) ? value[0] ?? '' : value ?? '';
}
