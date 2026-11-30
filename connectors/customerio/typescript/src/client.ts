// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  SecretString,
  newQueryBranch,
  newQueryRetry,
  type Call,
  type CredentialProvider,
  type Failure,
  type Query,
  type QueryAttempt,
  type QueryDefinition,
} from '@superdurable/connectors-sdk';
import {
  BodyTooLargeError,
  isHeaderSafeCredential,
  parseRetryAfter,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import {
  GetCustomersByEmailDefinition,
  GetCampaignDefinition,
  ListCampaignsDefinition,
  GetCampaignMetricsDefinition,
} from './generated/definitions.js';
import type {
  Config,
  Credentials,
  CustomerLookupPage,
  GetCustomersByEmailInput,
  CampaignSummary,
  CampaignsPage,
  CampaignMetrics,
  GetCampaignInput,
  ListCampaignsInput,
  GetCampaignMetricsInput,
} from './generated/models.js';

const emptyCustomers = (): CustomerLookupPage => ({ email: '', customerIDs: [] });

/** Injectable provider sender for tests and local applications. */
export interface CustomerioClientOptions {
  /** Provider sender; omitted uses the SDK transport. */ send?: (
    request: ProviderRequest,
  ) => Promise<ProviderResponse>;
}

interface Exchange {
  status: number;
  body: Uint8Array;
  retryAfterMs: number;
  error?: 'credential' | 'request' | 'tooLarge';
}

/** Authenticated Customer.io App API client for customer and campaign reads. */
export class CustomerioClient {
  private readonly baseURL: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly send: (request: ProviderRequest) => Promise<ProviderResponse>;

  /** Validate provider configuration without contacting Customer.io. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    options: CustomerioClientOptions = {},
  ) {
    if (!config || !credentials)
      throw new TypeError('Customer.io configuration and credentials are required');
    this.baseURL = validateBaseURL(config.baseUrl ?? 'https://api.customer.io').replace(/\/$/, '');
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (
      !Number.isSafeInteger(this.timeoutMs) ||
      this.timeoutMs <= 0 ||
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('Customer.io request limits must be positive integers');
    this.send = options.send ?? sendProviderRequest;
  }

  /** Bind the getCustomersByEmail Query. */ getCustomersByEmail(): GetCustomersByEmailOperation {
    return new GetCustomersByEmailOperation(this);
  }

  /** Bind the GetCampaign App API query. */
  getCampaign(): GetCampaignOperation {
    return new GetCampaignOperation((call, path) => this.getPath(call, path));
  }

  /** Bind the ListCampaigns App API query. */
  listCampaigns(): ListCampaignsOperation {
    return new ListCampaignsOperation((call, path) => this.getPath(call, path));
  }

  /** Bind the GetCampaignMetrics App API query. */
  getCampaignMetrics(): GetCampaignMetricsOperation {
    return new GetCampaignMetricsOperation((call, path) => this.getPath(call, path));
  }

  /** Resolve credentials and send one bounded customer lookup. */
  async get(call: Call, email: string): Promise<Exchange> {
    return this.getPath(call, '/v1/customers?' + new URLSearchParams({ email }).toString());
  }

  private async getPath(call: Call, path: string): Promise<Exchange> {
    let privateKey: string;
    try {
      const credentials = await this.credentials.resolve(call, call.context.cancellationSignal);
      privateKey = credentials.privateKey instanceof SecretString ? credentials.privateKey.reveal() : '';
    } catch {
      return emptyExchange('credential');
    }
    if (!isHeaderSafeCredential(privateKey)) return emptyExchange('credential');
    const request: ProviderRequest = {
      url: this.baseURL + path,
      method: 'GET',
      headers: { Accept: 'application/json', Authorization: `Bearer ${privateKey}` },
      maxResponseBytes: this.maxResponseBytes,
      timeoutMs: this.timeoutMs,
      addressPolicy: this.baseURL.startsWith('https://') ? 'publicHTTPS' : 'privateNetworkHTTP',
      signal: call.context.cancellationSignal,
    };
    let response: ProviderResponse;
    let isTooLarge = false;
    try {
      response = await this.send(request);
    } catch (error) {
      if (error instanceof BodyTooLargeError && error.status !== undefined) {
        response = { status: error.status, headers: error.headers ?? {}, body: new Uint8Array() };
        isTooLarge = true;
      } else return emptyExchange('request');
    }
    const retryAfterMs = parseRetryAfter(header(response.headers, 'retry-after'));
    if (isTooLarge || response.body.length > this.maxResponseBytes)
      return { status: response.status, body: new Uint8Array(), retryAfterMs, error: 'tooLarge' };
    return { status: response.status, body: response.body, retryAfterMs };
  }
}

/** Look up Customer.io profile IDs by exact email address. */
export class GetCustomersByEmailOperation implements Query<GetCustomersByEmailInput, CustomerLookupPage> {
  /** Bind the provider client. */ constructor(private readonly client: CustomerioClient) {}
  /** Return the generated Query definition. */ definition(): QueryDefinition {
    return GetCustomersByEmailDefinition;
  }
  /** Classify provider outcomes consistently with Go. */
  async invoke(call: Call, input: GetCustomersByEmailInput): Promise<QueryAttempt<CustomerLookupPage>> {
    if (!isValidEmail(input?.email))
      return newQueryBranch(
        'defect',
        emptyCustomers(),
        {},
        {
          kind: 'VALIDATION',
          provider: 'customerio',
          operation: 'getCustomersByEmail',
          message: 'email must be one valid address of at most 320 bytes',
        },
      );
    const exchange = await this.client.get(call, input.email);
    return classify(exchange, 'getCustomersByEmail', emptyCustomers(), 'found', (body) =>
      decodeCustomers(body, input.email),
    );
  }
}

type ReadAppPath = (call: Call, path: string) => Promise<Exchange>;

function invalidInput<T>(operation: string, empty: T): QueryAttempt<T> {
  return newQueryBranch(
    'defect',
    empty,
    {},
    { kind: 'VALIDATION', provider: 'customerio', operation, message: 'Invalid Customer.io query input' },
  );
}

function classify<T>(
  exchange: Exchange,
  operation: string,
  empty: T,
  success: string,
  decode: (body: Uint8Array) => T | undefined,
  supportsNotFound = false,
): QueryAttempt<T> {
  const failure = (kind: Failure['kind'], message: string): Failure => ({
    kind,
    message,
    provider: 'customerio',
    operation,
  });
  const branch = (name: string, kind: Failure['kind'], message: string) =>
    newQueryBranch(name, empty, {}, failure(kind, message));
  if (exchange.error === 'credential')
    return branch('defect', 'AUTHENTICATION', 'Customer.io credentials are unavailable or invalid');
  if (exchange.error === 'request')
    return newQueryRetry(failure('TRANSPORT', 'Customer.io request failed'), 0);
  if (exchange.status === 429)
    return newQueryRetry(
      failure('RATE_LIMIT', 'Customer.io rate limited the request'),
      exchange.retryAfterMs,
    );
  if (exchange.status === 408 || exchange.status >= 500)
    return newQueryRetry(
      failure('AVAILABILITY', 'Customer.io is temporarily unavailable'),
      exchange.retryAfterMs,
    );
  if (exchange.status === 404 && supportsNotFound)
    return branch('notFound', 'NOT_FOUND', 'Customer.io campaign was not found');
  if (exchange.status !== 200)
    return branch('providerRejected', 'PROVIDER_REJECTION', `Customer.io rejected HTTP ${exchange.status}`);
  if (exchange.error === 'tooLarge')
    return branch(
      'invalidResponse',
      'RESPONSE_TOO_LARGE',
      'Customer.io response exceeded the configured limit',
    );
  const output = decode(exchange.body);
  if (output === undefined)
    return branch('invalidResponse', 'PROTOCOL', 'Customer.io returned invalid query data');
  return newQueryBranch(success, output);
}

function campaignSummary(value: unknown): CampaignSummary | undefined {
  const fields = objectFields(value);
  if (
    !fields ||
    !positiveID(fields.id) ||
    typeof fields.name !== 'string' ||
    !fields.name.trim() ||
    (fields.active != null && typeof fields.active !== 'boolean') ||
    (fields.state != null && typeof fields.state !== 'string')
  )
    return undefined;
  return { id: fields.id, name: fields.name, active: fields.active ?? false, state: fields.state ?? '' };
}
function positiveID(value: unknown): value is number {
  return typeof value === 'number' && Number.isSafeInteger(value) && value > 0;
}
function objectFields(value: unknown): Record<string, unknown> | undefined {
  return isObject(value)
    ? Object.fromEntries(Object.entries(value).map(([k, v]) => [k.toLowerCase(), v]))
    : undefined;
}
function envelope(body: Uint8Array): Record<string, unknown> | undefined {
  try {
    const document: unknown = JSON.parse(
      new TextDecoder().decode(body),
      (_key: string, value: unknown, context?: { source?: string }) =>
        typeof value === 'number' && context?.source && !/^-?\d+$/.test(context.source)
          ? Symbol('non-integer')
          : value,
    );
    return objectFields(document);
  } catch {
    return undefined;
  }
}
function campaignsPage(body: Uint8Array): CampaignsPage | undefined {
  const rows = envelope(body)?.campaigns;
  if (!Array.isArray(rows)) return undefined;
  const campaigns: CampaignSummary[] = [];
  for (const row of rows) {
    const campaign = campaignSummary(row);
    if (!campaign) return undefined;
    campaigns.push(campaign);
  }
  return { campaigns };
}
function campaignMetrics(body: Uint8Array, campaignId: number): CampaignMetrics | undefined {
  const series = objectFields(envelope(body)?.metric)?.series;
  if (!isObject(series)) return undefined;
  const output: Array<[string, number[]]> = [];
  for (const [name, counts] of Object.entries(series)) {
    if (!name || !Array.isArray(counts)) return undefined;
    const values: number[] = [];
    for (const count of counts) {
      if (count !== null && (typeof count !== 'number' || !Number.isSafeInteger(count) || count < 0))
        return undefined;
      values.push(count ?? 0);
    }
    output.push([name, values]);
  }
  return { campaignId, series: Object.fromEntries(output) };
}

function isValidEmail(value: unknown): value is string {
  return (
    typeof value === 'string' &&
    value.length > 0 &&
    value.trim() === value &&
    new TextEncoder().encode(value).length <= 320 &&
    /^[^\s@]+@[^\s@]+$/.test(value) &&
    !/(?:[\uD800-\uDBFF](?![\uDC00-\uDFFF])|(?<![\uD800-\uDBFF])[\uDC00-\uDFFF])/.test(value)
  );
}
function emptyExchange(error: NonNullable<Exchange['error']>): Exchange {
  return { status: 0, body: new Uint8Array(), retryAfterMs: 0, error };
}
function header(headers: ProviderResponse['headers'], name: string): string {
  const entry = Object.entries(headers).find(([key]) => key.toLowerCase() === name.toLowerCase())?.[1];
  return Array.isArray(entry) ? (entry[0] ?? '') : (entry ?? '');
}
function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}
function decodeCustomers(body: Uint8Array, email: string): CustomerLookupPage | undefined {
  let raw: unknown;
  try {
    raw = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(body)) as unknown;
  } catch {
    return undefined;
  }
  if (!isObject(raw) || !Array.isArray(raw.results)) return undefined;
  const customerIDs: string[] = [];
  for (const result of raw.results) {
    if (!isObject(result) || typeof result.cio_id !== 'string' || !result.cio_id) return undefined;
    customerIDs.push(result.cio_id);
  }
  return { email, customerIDs };
}

/** Execute the GetCampaign App API query inside a Dex Step. */
export class GetCampaignOperation implements Query<GetCampaignInput, CampaignSummary> {
  /** Bind the authenticated App API reader. */ constructor(private readonly read: ReadAppPath) {}
  /** Return the manifest query definition. */ definition(): QueryDefinition {
    return GetCampaignDefinition;
  }
  /** Classify one bounded provider response. */
  async invoke(call: Call, input: GetCampaignInput): Promise<QueryAttempt<CampaignSummary>> {
    const empty = { id: 0, name: '', active: false, state: '' };
    if (!positiveID(input?.campaignId)) return invalidInput('getCampaign', empty);
    return classify(
      await this.read(call, `/v1/campaigns/${input.campaignId}`),
      'getCampaign',
      empty,
      'found',
      (body) => campaignSummary(envelope(body)?.campaign),
      true,
    );
  }
}

/** Execute the ListCampaigns App API query inside a Dex Step. */
export class ListCampaignsOperation implements Query<ListCampaignsInput, CampaignsPage> {
  /** Bind the authenticated App API reader. */ constructor(private readonly read: ReadAppPath) {}
  /** Return the manifest query definition. */ definition(): QueryDefinition {
    return ListCampaignsDefinition;
  }
  /** Classify one bounded provider response. */
  async invoke(call: Call): Promise<QueryAttempt<CampaignsPage>> {
    return classify<CampaignsPage>(
      await this.read(call, '/v1/campaigns'),
      'listCampaigns',
      { campaigns: [] },
      'listed',
      campaignsPage,
    );
  }
}

/** Execute the GetCampaignMetrics App API query inside a Dex Step. */
export class GetCampaignMetricsOperation implements Query<GetCampaignMetricsInput, CampaignMetrics> {
  /** Bind the authenticated App API reader. */ constructor(private readonly read: ReadAppPath) {}
  /** Return the manifest query definition. */ definition(): QueryDefinition {
    return GetCampaignMetricsDefinition;
  }
  /** Classify one bounded provider response. */
  async invoke(call: Call, input: GetCampaignMetricsInput): Promise<QueryAttempt<CampaignMetrics>> {
    const empty: CampaignMetrics = { campaignId: 0, series: {} };
    if (
      !positiveID(input?.campaignId) ||
      !positiveID(input.startUnix) ||
      !positiveID(input.endUnix) ||
      input.startUnix >= input.endUnix ||
      input.endUnix - input.startUnix > 10 * 366 * 86400 ||
      !['hours', 'days', 'weeks', 'months'].includes(input.resolution)
    )
      return invalidInput('getCampaignMetrics', empty);
    const query = new URLSearchParams({
      end: String(input.endUnix),
      res: input.resolution,
      start: String(input.startUnix),
      version: '2',
    });
    return classify(
      await this.read(call, `/v1/campaigns/${input.campaignId}/metrics?${query}`),
      'getCampaignMetrics',
      empty,
      'found',
      (body) => campaignMetrics(body, input.campaignId),
      true,
    );
  }
}
