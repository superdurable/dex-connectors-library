// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, ReauthorizationRequiredError, resolveCredential, type Call, type CredentialProvider, type CredentialRefreshDriver } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { Config, Credentials } from './generated/models.js';
import { ListAdAccountsOperation, ListCampaignGroupsOperation, ListCampaignsOperation, ListCreativesOperation, GetAdAccountOperation, GetCampaignGroupOperation, GetCampaignOperation, GetCreativeOperation } from './operations.js';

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
  private readonly marketingVersion: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate settings without contacting Ads. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: AdsClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Ads configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://api.linkedin.com');
    this.marketingVersion = config.marketingVersion || '202609';
    if (!/^[0-9]{4}(0[1-9]|1[0-2])$/.test(this.marketingVersion)) throw new TypeError('LinkedIn Marketing API version must be YYYYMM');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Ads request limits are invalid');
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'LinkedIn Ads', auth: Authorization, credentialFields: CredentialFields,
    });
    this.sendRequest = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the ad account page Query. */ listAdAccounts(): ListAdAccountsOperation { return new ListAdAccountsOperation(this); }

  /** Read campaign groups by status. */
  listCampaignGroups(): ListCampaignGroupsOperation { return new ListCampaignGroupsOperation(this); }

  /** Read campaigns by status. */
  listCampaigns(): ListCampaignsOperation { return new ListCampaignsOperation(this); }

  /** Read creatives for one campaign. */
  listCreatives(): ListCreativesOperation { return new ListCreativesOperation(this); }

  /** Read one advertising account. */
  getAdAccount(): GetAdAccountOperation { return new GetAdAccountOperation(this); }

  /** Read one campaign group. */
  getCampaignGroup(): GetCampaignGroupOperation { return new GetCampaignGroupOperation(this); }

  /** Read one campaign. */
  getCampaign(): GetCampaignOperation { return new GetCampaignOperation(this); }

  /** Read one creative by its sponsored creative URN. */
  getCreative(): GetCreativeOperation { return new GetCreativeOperation(this); }

  /** Send one bounded GET with a bearer token held outside Flow state. */
  async get(call: Call, path: string, finder = false): Promise<AdsExchange> {
    let token: string;
    try {
      const resolved = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      token = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
      if (!token || !isHeaderSafeCredential(token)) return failedExchange('credential');
    } catch (error) {
      return failedExchange(error instanceof ReauthorizationRequiredError ? 'credential' : 'refresh');
    }
    const request: ProviderRequest = {
      url: this.baseURL + path, method: 'GET', headers: {
        Accept: 'application/json', Authorization: `Bearer ${token}`,
        'Linkedin-Version': this.marketingVersion, 'X-Restli-Protocol-Version': '2.0.0',
        ...(finder ? { 'X-RestLi-Method': 'FINDER' } : {}),
      },
      maxResponseBytes: this.maxResponseBytes, timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    try { response = await this.sendRequest(request); }
    catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined)
        return { ...failedExchange('tooLarge'), status: error.status, retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()) };
      if (error instanceof ProviderTransportError) return failedExchange('request');
      return failedExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (response.body.byteLength > this.maxResponseBytes)
      return { ...failedExchange('tooLarge'), status: response.status, retryAfterMs };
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
