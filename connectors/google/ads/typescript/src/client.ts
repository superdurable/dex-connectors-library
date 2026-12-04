// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, ReauthorizationRequiredError, resolveCredential, type Call, type CredentialProvider, type CredentialRefreshDriver } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { Config, Credentials } from './generated/models.js';
import { CreateCampaignOperation, GetCampaignOperation, ListCampaignsOperation, RemoveCampaignOperation, UpdateCampaignStatusOperation } from './campaigns.js';
import { ListAccessibleCustomersOperation } from './operations.js';

/** Injectable Ads transport and OAuth refresh dependencies. */
export interface AdsClientOptions {
  /** Provider sender; omitted uses the SDK HTTP transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Refresh driver; omitted uses the manifest declaration. */ refreshDriver?: CredentialRefreshDriver<Credentials>;
  /** Clock used for Retry-After dates. */ now?: () => Date;
}

/** One bounded provider response or a classified local failure. */
export interface AdsExchange {
  /** HTTP status, or zero before response headers. */ status: number;
  /** Response bytes retained only during this call. */ body: Uint8Array;
  /** Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Safe local failure class. */ error?: 'credential' | 'refresh' | 'request' | 'tooLarge';
}

/** Ads client resolving renewable OAuth credentials for each call. */
export class AdsClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate settings without contacting Ads. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: AdsClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Ads configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://googleads.googleapis.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Ads request limits are invalid');
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'Ads', auth: Authorization, credentialFields: CredentialFields,
    });
    this.sendRequest = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the customer page Query. */ listAccessibleCustomers(): ListAccessibleCustomersOperation { return new ListAccessibleCustomersOperation(this); }

  /** Send one bounded GET with a bearer token held outside Flow state. */
  async get(call: Call, path: string): Promise<AdsExchange> {
    return this.request(call, path, 'GET', call.context.cancellationSignal);
  }

  /** Send a bounded JSON request, optionally acting through a manager account. */
  async post(call: Call, path: string, payload: object, manager?: string, signal = call.context.cancellationSignal): Promise<AdsExchange> {
    return this.request(call, path, 'POST', signal, Buffer.from(JSON.stringify(payload)), manager);
  }

  /** Bind the campaign page Query. */ listCampaigns(): ListCampaignsOperation { return new ListCampaignsOperation(this); }
  /** Bind the campaign lookup Query. */ getCampaign(): GetCampaignOperation { return new GetCampaignOperation(this); }
  /** Bind the fenced campaign creation Mutation. */ createCampaign(): CreateCampaignOperation { return new CreateCampaignOperation(this); }
  /** Bind the serving status Mutation. */ updateCampaignStatus(): UpdateCampaignStatusOperation { return new UpdateCampaignStatusOperation(this); }
  /** Bind the campaign removal Mutation. */ removeCampaign(): RemoveCampaignOperation { return new RemoveCampaignOperation(this); }

  private async request(call: Call, path: string, method: 'GET' | 'POST', signal: AbortSignal, body?: Uint8Array, manager?: string): Promise<AdsExchange> {
    let token: string;
    try {
      const resolved = await resolveCredential(this.credentials, call, this.refreshDriver, signal);
      token = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
      if (!token || !isHeaderSafeCredential(token)) return failedExchange('credential');
    } catch (error) {
      return failedExchange(error instanceof ReauthorizationRequiredError ? 'credential' : 'refresh');
    }
    const request: ProviderRequest = {
      url: this.baseURL + path, method,
      headers: {
        Accept: 'application/json',
        Authorization: `Bearer ${token}`,
        ...(body && { 'Content-Type': 'application/json' }),
        ...(manager && { 'login-customer-id': manager }),
      },
      ...(body && { body }),
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { ...failedExchange('tooLarge'), status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()) };
      if (method === 'POST' && error instanceof ProviderTransportError && error.status !== undefined)
        return { ...failedExchange('request'), status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()) };
      return failedExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (Buffer.from(response.body).includes(token)) return { ...failedExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

function failedExchange(error: NonNullable<AdsExchange['error']>): AdsExchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(value) ? value[0] ?? '' : value ?? '';
}
