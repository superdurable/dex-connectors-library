// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, ReauthorizationRequiredError, resolveCredential, type Call, type CredentialProvider, type CredentialRefreshDriver } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { Config, Credentials } from './generated/models.js';
import { ListCustomersOperation, CreateCustomerOperation, UpdateCustomerOperation, DeleteCustomerOperation, ListVendorsOperation, GetVendorOperation, CreateVendorOperation, UpdateVendorOperation, DeleteVendorOperation } from './management.js';
import { GetCustomerOperation } from './operations.js';

/** Injectable Oracle NetSuite transport and OAuth refresh dependencies. */
export interface OracleNetSuiteClientOptions {
  /** Provider sender; omitted uses the SDK HTTP transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Refresh driver; omitted uses the manifest declaration. */ refreshDriver?: CredentialRefreshDriver<Credentials>;
  /** Clock used for Retry-After dates. */ now?: () => Date;
}

/** One bounded provider response or a classified local failure. */
export interface OracleNetSuiteExchange {
  /** HTTP status, or zero before response headers. */ status: number;
  /** Response bytes retained only during this call. */ body: Uint8Array;
  /** Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Resource path reported by a create response. */ location?: string;
  /** Safe local failure class. */ error?: 'credential' | 'refresh' | 'request' | 'tooLarge';
}

/** Oracle NetSuite client resolving renewable OAuth credentials for each call. */
export class OracleNetSuiteClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate settings without contacting Oracle NetSuite. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: OracleNetSuiteClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('Oracle NetSuite configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl);
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('Oracle NetSuite request limits are invalid');
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'Oracle NetSuite', auth: Authorization, credentialFields: CredentialFields,
      settings: {
        authorizationEndpoint: config.authorizationEndpoint,
        tokenEndpoint: config.tokenEndpoint,
      },
    });
    this.sendRequest = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the customer Query. */ getCustomer(): GetCustomerOperation { return new GetCustomerOperation(this); }

  /** Bind the list customers operation. */
  listCustomers(): ListCustomersOperation { return new ListCustomersOperation(this); }

  /** Bind the create customer operation. */
  createCustomer(): CreateCustomerOperation { return new CreateCustomerOperation(this); }

  /** Bind the update customer operation. */
  updateCustomer(): UpdateCustomerOperation { return new UpdateCustomerOperation(this); }

  /** Bind the delete customer operation. */
  deleteCustomer(): DeleteCustomerOperation { return new DeleteCustomerOperation(this); }

  /** Bind the list vendors operation. */
  listVendors(): ListVendorsOperation { return new ListVendorsOperation(this); }

  /** Bind the get vendor operation. */
  getVendor(): GetVendorOperation { return new GetVendorOperation(this); }

  /** Bind the create vendor operation. */
  createVendor(): CreateVendorOperation { return new CreateVendorOperation(this); }

  /** Bind the update vendor operation. */
  updateVendor(): UpdateVendorOperation { return new UpdateVendorOperation(this); }

  /** Bind the delete vendor operation. */
  deleteVendor(): DeleteVendorOperation { return new DeleteVendorOperation(this); }

  /** Send one bounded GET with a bearer token held outside Flow state. */
  async get(call: Call, path: string): Promise<OracleNetSuiteExchange> {
    return this.request(call, 'GET', path);
  }

  /** Send a bounded request with dispatch evidence for retries. */
  async request(call: Call, method: string, path: string, payload?: Record<string, unknown>, signal = call.context.cancellationSignal): Promise<OracleNetSuiteExchange> {
    let token: string;
    try {
      const resolved = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      token = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
      if (!token || !isHeaderSafeCredential(token)) return failedExchange('credential');
    } catch (error) {
      return failedExchange(error instanceof ReauthorizationRequiredError ? 'credential' : 'refresh');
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
        retryAfterMs: parseRetryAfter(header(error.headers ?? {}, 'retry-after'), this.now()) };
      return failedExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'), this.now());
    if (Buffer.from(response.body).includes(token)) return { ...failedExchange('credential'), status: response.status, retryAfterMs };
    return { status: response.status, body: response.body, retryAfterMs, location: header(response.headers, 'location') };
  }
}

function failedExchange(error: NonNullable<OracleNetSuiteExchange['error']>): OracleNetSuiteExchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(value) ? value[0] ?? '' : value ?? '';
}
