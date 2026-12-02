// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { SecretString, ReauthorizationRequiredError, resolveCredential, type Call, type CredentialProvider, type CredentialRefreshDriver } from '@superdurable/connectors-sdk';
import { ManifestCredentialRefreshDriver } from '@superdurable/connectors-sdk/oauthtoken';
import { BodyTooLargeError, ProviderTransportError, isHeaderSafeCredential, parseRetryAfter, sendProviderRequest, validateBaseURL, type ProviderRequest, type ProviderResponse } from '@superdurable/connectors-sdk/providerhttp';
import { Authorization, CredentialFields } from './generated/refresh.js';
import type { Config, Credentials } from './generated/models.js';
import { ListDatasetsOperation } from './operations.js';
import { GetDatasetOperation, ListTablesOperation, GetTableOperation, ListTableRowsOperation, RunReadQueryOperation, GetQueryResultsOperation } from './reads.js';

/** Injectable BigQuery transport and OAuth refresh dependencies. */
export interface BigQueryClientOptions {
  /** Provider sender; omitted uses the SDK HTTP transport. */ send?: (request: ProviderRequest) => Promise<ProviderResponse>;
  /** Refresh driver; omitted uses the manifest declaration. */ refreshDriver?: CredentialRefreshDriver<Credentials>;
  /** Clock used for Retry-After dates. */ now?: () => Date;
}

/** One bounded provider response or a classified local failure. */
export interface BigQueryExchange {
  /** HTTP status, or zero before response headers. */ status: number;
  /** Response bytes retained only during this call. */ body: Uint8Array;
  /** Retry-After delay in milliseconds. */ retryAfterMs: number;
  /** Safe local failure class. */ error?: 'credential' | 'refresh' | 'request' | 'tooLarge';
}

/** BigQuery client resolving renewable OAuth credentials for each call. */
export class BigQueryClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly refreshDriver: CredentialRefreshDriver<Credentials>;
  private readonly sendRequest: (request: ProviderRequest) => Promise<ProviderResponse>;
  private readonly now: () => Date;

  /** Validate settings without contacting BigQuery. */
  constructor(config: Config, private readonly credentials: CredentialProvider<Credentials>, options: BigQueryClientOptions = {}) {
    if (!config || !credentials) throw new TypeError('BigQuery configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl || 'https://bigquery.googleapis.com');
    this.timeoutMs = config.timeoutMs || 15_000;
    this.maxResponseBytes = config.maxResponseBytes || 2_097_152;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0 || !Number.isSafeInteger(this.maxResponseBytes) || this.maxResponseBytes <= 0)
      throw new TypeError('BigQuery request limits are invalid');
    this.refreshDriver = options.refreshDriver ?? new ManifestCredentialRefreshDriver<Credentials>({
      providerName: 'BigQuery', auth: Authorization, credentialFields: CredentialFields,
    });
    this.sendRequest = options.send ?? sendProviderRequest;
    this.now = options.now ?? (() => new Date());
  }

  /** Bind the dataset page Query. */ listDatasets(): ListDatasetsOperation { return new ListDatasetsOperation(this); }

  /** Read one dataset by project and dataset ID. */
  getDataset(): GetDatasetOperation { return new GetDatasetOperation(this); }

  /** Read one page of table identities from a dataset. */
  listTables(): ListTablesOperation { return new ListTablesOperation(this); }

  /** Read one table and its top-level schema. */
  getTable(): GetTableOperation { return new GetTableOperation(this); }

  /** Read one bounded page of table rows. */
  listTableRows(): ListTableRowsOperation { return new ListTableRowsOperation(this); }

  /** Submit one SELECT statement with a billing ceiling. */
  runReadQuery(): RunReadQueryOperation { return new RunReadQueryOperation(this); }

  /** Read one result page for a query job. */
  getQueryResults(): GetQueryResultsOperation { return new GetQueryResultsOperation(this); }

  /** Send one bounded GET with a bearer token held outside Flow state. */
  async get(call: Call, path: string): Promise<BigQueryExchange> {
    return this.request(call, 'GET', path);
  }

  /** Submit one bounded query request with the project's bearer credential. */
  async postQuery(call: Call, path: string, payload: Record<string, string | number | boolean>): Promise<BigQueryExchange> {
    return this.request(call, 'POST', path, Buffer.from(JSON.stringify(payload)));
  }

  private async request(call: Call, method: 'GET' | 'POST', path: string, body?: Uint8Array): Promise<BigQueryExchange> {
    let token: string;
    try {
      const resolved = await resolveCredential(this.credentials, call, this.refreshDriver, call.context.cancellationSignal);
      token = resolved.accessToken instanceof SecretString ? resolved.accessToken.reveal() : '';
      if (!token || !isHeaderSafeCredential(token)) return failedExchange('credential');
    } catch (error) {
      return failedExchange(error instanceof ReauthorizationRequiredError ? 'credential' : 'refresh');
    }
    const request: ProviderRequest = {
      url: this.baseURL + path, method, headers: {
        Accept: 'application/json', Authorization: `Bearer ${token}`, ...(body ? { 'Content-Type': 'application/json' } : {}),
      },
      ...(body ? { body } : {}),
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

function failedExchange(error: NonNullable<BigQueryExchange['error']>): BigQueryExchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const value = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(value) ? value[0] ?? '' : value ?? '';
}
