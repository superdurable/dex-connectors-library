// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  NoDataError,
  decodeCurrency,
  decodeMatches,
  decodeMarkets,
  decodeMovers,
} from './market-data.js';
import { z } from 'zod';
import {
  SecretString,
  defaultConnectorStepExecuteRetryPolicy,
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
  ProviderTransportError,
  isHeaderSafeCredential,
  parseRetryAfter,
  sendProviderRequest,
  validateBaseURL,
  type ProviderRequest,
  type ProviderResponse,
} from '@superdurable/connectors-sdk/providerhttp';
import type { LoadedProject } from '@superdurable/connectors-sdk/projectconfig';
import {
  Connection,
  newConnection,
  newConnectionWithOperations,
  newProjectConnection as generatedProjectConnection,
  type Operations,
} from './generated/connection.js';
import {
  newGetGlobalQuoteStep,
  newGetTimeSeriesDailyStep,
} from './generated/steps.js';
import {
  SearchSymbolsDefinition,
  GetCurrencyExchangeRateDefinition,
  GetMarketStatusDefinition,
  GetTopGainersLosersDefinition,
  ConnectorID,
  GetGlobalQuoteDefinition as GeneratedGlobalQuoteDefinition,
  GetTimeSeriesDailyDefinition as GeneratedTimeSeriesDailyDefinition,
} from './generated/definitions.js';
import type {
  SymbolSearchInput,
  SymbolSearchOutput,
  CurrencyPairInput,
  CurrencyExchangeRateOutput,
  MarketStatusInput,
  MarketStatusOutput,
  MarketMoversInput,
  MarketMoversOutput,
  Config,
  Credentials,
  DailyPrice,
  DailySeriesOutput,
  GlobalQuoteOutput,
  StockInput,
} from './generated/models.js';

export {
  Connection,
  newConnection,
  newConnectionWithOperations,
  newGetGlobalQuoteStep,
  newGetTimeSeriesDailyStep,
};
export * from './generated/definitions.js';
export * from './generated/models.js';
export * from './generated/steps.js';
export type { Operations };

/** Quote contract with the Dex connector retry defaults. */
export const GetGlobalQuoteDefinition: QueryDefinition = {
  ...GeneratedGlobalQuoteDefinition,
  stepDefaults: {
    ...GeneratedGlobalQuoteDefinition.stepDefaults,
    executeRetry: defaultConnectorStepExecuteRetryPolicy(),
  },
};
/** Daily series contract with the Dex connector retry defaults. */
export const GetTimeSeriesDailyDefinition: QueryDefinition = {
  ...GeneratedTimeSeriesDailyDefinition,
  stepDefaults: {
    ...GeneratedTimeSeriesDailyDefinition.stepDefaults,
    executeRetry: defaultConnectorStepExecuteRetryPolicy(),
  },
};

const emptyQuote: GlobalQuoteOutput = {
  symbol: '',
  price: '',
  latestTradingDay: '',
};
const emptyDailySeries: DailySeriesOutput = { symbol: '', days: [] };
const symbolPattern = /^[A-Za-z0-9][A-Za-z0-9._-]{0,24}$/;

type Branches = {
  found: string;
  notFound?: string;
  providerRejected: string;
  invalidResponse: string;
  defect: string;
};
const quoteBranches: Branches = {
  found: 'found',
  notFound: 'notFound',
  providerRejected: 'providerRejected',
  invalidResponse: 'invalidResponse',
  defect: 'defect',
};
const dailyBranches: Branches = quoteBranches;
const listBranches: Branches = {
  found: 'found',
  providerRejected: 'providerRejected',
  invalidResponse: 'invalidResponse',
  defect: 'defect',
};

function failure(
  operation: string,
  kind: Failure['kind'],
  message: string,
): Failure {
  return { provider: ConnectorID, operation, kind, message };
}

function branch<Output>(
  call: Call,
  operation: string,
  branchId: string,
  value: Output,
  kind: Failure['kind'],
  message: string,
): QueryAttempt<Output> {
  return newQueryBranch(
    branchId,
    value,
    {
      callId: call.id,
      provider: ConnectorID,
      observedAt: new Date().toISOString(),
    },
    failure(operation, kind, message),
  );
}

function found<Output>(call: Call, value: Output): QueryAttempt<Output> {
  return newQueryBranch('found', value, {
    callId: call.id,
    provider: ConnectorID,
    observedAt: new Date().toISOString(),
  });
}

/** Immutable provider client resolving credentials for each Dex call. */
export class Client implements Operations {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private readonly maxResponseBytes: number;
  private readonly quoteOperation: GetGlobalQuoteOperation;
  private readonly dailyOperation: GetTimeSeriesDailyOperation;

  /** Validate local configuration without contacting Alpha Vantage. */
  constructor(
    config: Config,
    private readonly credentials: CredentialProvider<Credentials>,
    private readonly send: (
      request: ProviderRequest,
    ) => Promise<ProviderResponse> = sendProviderRequest,
  ) {
    if (!credentials)
      throw new TypeError('Alpha Vantage credential source is required');
    this.baseUrl = validateBaseURL(
      config.baseUrl || 'https://www.alphavantage.co',
    );
    this.timeoutMs = config.timeoutMs ?? 15_000;
    this.maxResponseBytes = config.maxResponseBytes ?? 1_048_576;
    if (!Number.isSafeInteger(this.timeoutMs) || this.timeoutMs <= 0)
      throw new TypeError('timeoutMs must be positive milliseconds');
    if (
      !Number.isSafeInteger(this.maxResponseBytes) ||
      this.maxResponseBytes <= 0
    )
      throw new TypeError('maxResponseBytes must be positive bytes');
    this.quoteOperation = new GetGlobalQuoteOperation(this);
    this.dailyOperation = new GetTimeSeriesDailyOperation(this);
  }

  /** Return the global quote query. */ getGlobalQuote(): GetGlobalQuoteOperation {
    return this.quoteOperation;
  }
  /** Return the compact daily series query. */ getTimeSeriesDaily(): GetTimeSeriesDailyOperation {
    return this.dailyOperation;
  }

  /** Find matching ticker symbols by keyword. */ searchSymbols(): SearchSymbolsOperation {
    return new SearchSymbolsOperation(this);
  }
  /** Read the exchange rate for one currency pair. */ getCurrencyExchangeRate(): GetCurrencyExchangeRateOperation {
    return new GetCurrencyExchangeRateOperation(this);
  }
  /** Read trading venue status, optionally filtered by region. */ getMarketStatus(): GetMarketStatusOperation {
    return new GetMarketStatusOperation(this);
  }
  /** Read the US gainers, losers, and most actively traded tickers. */ getTopGainersLosers(): GetTopGainersLosersOperation {
    return new GetTopGainersLosersOperation(this);
  }

  /** Execute one safe read and classify its provider response. */
  async invokeJSONQuery<Output>(
    call: Call,
    input: StockInput,
    operation: string,
    functionName: string,
    branches: Branches,
    emptyValue: Output,
    decode: (body: unknown, symbol: string) => Output,
  ): Promise<QueryAttempt<Output>> {
    if (typeof input?.symbol !== 'string' || !symbolPattern.test(input.symbol))
      return branch(
        call,
        operation,
        branches.defect,
        emptyValue,
        'VALIDATION',
        'symbol is invalid',
      );
    const parameters: Record<string, string> = {
      function: functionName,
      symbol: input.symbol,
    };
    if (functionName === 'TIME_SERIES_DAILY') parameters.outputsize = 'compact';
    return this.readQuery(
      call,
      operation,
      parameters,
      branches,
      emptyValue,
      (document) => decode(document, input.symbol),
    );
  }

  /** Resolve the API key for this call, read a bounded JSON document and classify provider notices. */
  async readQuery<Output>(
    call: Call,
    operation: string,
    parameters: Record<string, string>,
    branches: Branches,
    emptyValue: Output,
    decode: (document: unknown, raw: string) => Output,
  ): Promise<QueryAttempt<Output>> {
    let credentials: Credentials;
    try {
      credentials = await this.credentials.resolve(
        call,
        call.context.cancellationSignal,
      );
    } catch {
      return branch(
        call,
        operation,
        branches.defect,
        emptyValue,
        'AUTHENTICATION',
        'connection credentials are unavailable or invalid',
      );
    }
    if (
      !(credentials.apiKey instanceof SecretString) ||
      !isHeaderSafeCredential(credentials.apiKey.reveal())
    ) {
      return branch(
        call,
        operation,
        branches.defect,
        emptyValue,
        'AUTHENTICATION',
        'connection credentials are unavailable or invalid',
      );
    }
    const query = new URLSearchParams({
      ...parameters,
      apikey: credentials.apiKey.reveal(),
    });
    query.sort();
    let response: ProviderResponse;
    let bodyError: 'tooLarge' | 'interrupted' | undefined;
    try {
      response = await this.send({
        url: `${this.baseUrl}/query?${query}`,
        method: 'GET',
        headers: { Accept: 'application/json' },
        maxResponseBytes: this.maxResponseBytes,
        timeoutMs: this.timeoutMs,
        addressPolicy: this.baseUrl.startsWith('https://')
          ? 'publicHTTPS'
          : 'privateNetworkHTTP',
        signal: call.context.cancellationSignal,
      });
    } catch (error) {
      if (
        (error instanceof BodyTooLargeError ||
          error instanceof ProviderTransportError) &&
        error.status !== undefined
      ) {
        response = {
          status: error.status,
          headers: error.headers ?? {},
          body: new Uint8Array(),
        };
        bodyError =
          error instanceof BodyTooLargeError ? 'tooLarge' : 'interrupted';
      } else if (error instanceof BodyTooLargeError) {
        return branch(
          call,
          operation,
          branches.invalidResponse,
          emptyValue,
          'RESPONSE_TOO_LARGE',
          'provider response exceeded the configured limit',
        );
      } else {
        return newQueryRetry(
          failure(operation, 'AVAILABILITY', 'provider request failed'),
        );
      }
    }
    const header = Object.entries(response.headers).find(
      ([name]) => name.toLowerCase() === 'retry-after',
    )?.[1];
    const retryAfter = parseRetryAfter(
      Array.isArray(header) ? (header[0] ?? '') : (header ?? ''),
    );
    if (response.status === 429)
      return newQueryRetry(
        failure(operation, 'RATE_LIMIT', 'provider rate limited the request'),
        retryAfter,
      );
    if (response.status === 408 || response.status >= 500)
      return newQueryRetry(
        failure(
          operation,
          'AVAILABILITY',
          'provider is temporarily unavailable',
        ),
        retryAfter,
      );
    if (response.status === 404 && branches.notFound)
      return branch(
        call,
        operation,
        branches.notFound,
        emptyValue,
        'NOT_FOUND',
        'provider did not find the resource',
      );
    if (response.status !== 200)
      return branch(
        call,
        operation,
        branches.providerRejected,
        emptyValue,
        'PROVIDER_REJECTION',
        `provider rejected the request with HTTP ${response.status}`,
      );
    if (
      bodyError === 'tooLarge' ||
      response.body.length > this.maxResponseBytes
    )
      return branch(
        call,
        operation,
        branches.invalidResponse,
        emptyValue,
        'RESPONSE_TOO_LARGE',
        'provider response exceeded the configured limit',
      );
    if (bodyError === 'interrupted')
      return newQueryRetry(
        failure(operation, 'AVAILABILITY', 'provider response was interrupted'),
      );
    const text = Buffer.from(response.body).toString('utf8');
    let document: unknown;
    try {
      document = JSON.parse(text) as unknown;
    } catch {
      return branch(
        call,
        operation,
        branches.invalidResponse,
        emptyValue,
        'PROTOCOL',
        'provider returned an invalid response',
      );
    }
    if (document && typeof document === 'object' && !Array.isArray(document)) {
      const signal = document as Record<string, unknown>;
      if (Object.hasOwn(signal, 'Note'))
        return newQueryRetry(
          failure(operation, 'RATE_LIMIT', 'Alpha Vantage rate limit notice'),
        );
      if (Object.hasOwn(signal, 'Information')) {
        const information =
          typeof signal.Information === 'string'
            ? signal.Information.toLowerCase()
            : '';
        if (
          information.includes('rate limit') ||
          information.includes('call frequency') ||
          information.includes('requests per day')
        )
          return newQueryRetry(
            failure(operation, 'RATE_LIMIT', 'Alpha Vantage rate limit notice'),
          );
        return branch(
          call,
          operation,
          branches.providerRejected,
          emptyValue,
          'PROVIDER_REJECTION',
          'Alpha Vantage rejected the request',
        );
      }
      if (Object.hasOwn(signal, 'Error Message'))
        return branch(
          call,
          operation,
          branches.providerRejected,
          emptyValue,
          'PROVIDER_REJECTION',
          'Alpha Vantage rejected the request',
        );
    }
    try {
      return found(call, decode(document, text));
    } catch (error) {
      if (error instanceof NoDataError && branches.notFound)
        return branch(
          call,
          operation,
          branches.notFound,
          emptyValue,
          'NOT_FOUND',
          'Alpha Vantage returned no data for the symbol',
        );
      return branch(
        call,
        operation,
        branches.invalidResponse,
        emptyValue,
        'PROTOCOL',
        'provider returned an invalid response',
      );
    }
  }
}

/** Read the latest quote for one stock symbol. */
export class GetGlobalQuoteOperation implements Query<
  StockInput,
  GlobalQuoteOutput
> {
  /** Bind the provider client. */ constructor(
    private readonly client: Client,
  ) {}
  /** Return the stable operation definition. */ definition(): QueryDefinition {
    return GetGlobalQuoteDefinition;
  }
  /** Invoke the Alpha Vantage GLOBAL_QUOTE endpoint once. */
  invoke(
    call: Call,
    input: StockInput,
  ): Promise<QueryAttempt<GlobalQuoteOutput>> {
    return this.client.invokeJSONQuery(
      call,
      input,
      'getGlobalQuote',
      'GLOBAL_QUOTE',
      quoteBranches,
      emptyQuote,
      decodeGlobalQuote,
    );
  }
}

/** Read compact daily prices for one stock symbol. */
export class GetTimeSeriesDailyOperation implements Query<
  StockInput,
  DailySeriesOutput
> {
  /** Bind the provider client. */ constructor(
    private readonly client: Client,
  ) {}
  /** Return the stable operation definition. */ definition(): QueryDefinition {
    return GetTimeSeriesDailyDefinition;
  }
  /** Invoke the Alpha Vantage TIME_SERIES_DAILY endpoint once. */
  invoke(
    call: Call,
    input: StockInput,
  ): Promise<QueryAttempt<DailySeriesOutput>> {
    return this.client.invokeJSONQuery(
      call,
      input,
      'getTimeSeriesDaily',
      'TIME_SERIES_DAILY',
      dailyBranches,
      emptyDailySeries,
      decodeDailySeries,
    );
  }
}

function record(value: unknown): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value))
    throw new TypeError('expected JSON object');
  return value as Record<string, unknown>;
}

function wireString(value: unknown): string {
  return typeof value === 'string' ? value : '';
}

function decodeGlobalQuote(body: unknown): GlobalQuoteOutput {
  const quote = record(record(body ?? {})['Global Quote'] ?? {});
  const output = {
    symbol: wireString(quote['01. symbol']),
    price: wireString(quote['05. price']),
    latestTradingDay: wireString(quote['07. latest trading day']),
  };
  if (!output.symbol && !output.price && !output.latestTradingDay)
    throw new NoDataError();
  if (!output.symbol || !output.price || !output.latestTradingDay)
    throw new TypeError('quote fields missing');
  return output;
}

function decodeDailySeries(body: unknown, symbol: string): DailySeriesOutput {
  const series = record(record(body ?? {})['Time Series (Daily)'] ?? {});
  if (Object.keys(series).length === 0) throw new NoDataError();
  const days: DailyPrice[] = Object.entries(series).map(([date, value]) => {
    const point = record(value);
    const day = {
      date,
      open: wireString(point['1. open']),
      high: wireString(point['2. high']),
      low: wireString(point['3. low']),
      close: wireString(point['4. close']),
      volume: wireString(point['5. volume']),
    };
    if (!day.open || !day.high || !day.low || !day.close || !day.volume)
      throw new TypeError('daily point incomplete');
    return day;
  });
  days.sort((left, right) => right.date.localeCompare(left.date));
  return { symbol, days };
}

/** Open a named Dex Web connection and resolve its secret for each request. */
export function newProjectConnection(
  project: LoadedProject,
  connectionName: string,
): Connection {
  return generatedProjectConnection(
    project,
    connectionName,
    (loadedProject, name) => {
      const selected = loadedProject.configuration.connections.find(
        (entry) =>
          entry.connectorId === ConnectorID && entry.connectionName === name,
      );
      if (!selected)
        throw new TypeError(
          'Alpha Vantage project connection is not configured',
        );
      const fields = z
        .strictObject({
          baseUrl: z.string().optional(),
          timeout: z.union([z.string(), z.number().int()]).optional(),
          maxResponseBytes: z.number().int().optional(),
        })
        .parse(selected.configuration);
      const timeoutMs =
        typeof fields.timeout === 'number'
          ? Math.ceil(fields.timeout / 1_000_000)
          : fields.timeout
            ? parseDurationMilliseconds(fields.timeout)
            : undefined;
      const credentials: CredentialProvider<Credentials> = {
        async resolve(_call, signal) {
          const privateFields = await loadedProject.resolveCredential(
            ConnectorID,
            name,
            signal,
          );
          if (typeof privateFields.api_key !== 'string')
            throw new TypeError('Alpha Vantage API key is unavailable');
          return { apiKey: new SecretString(privateFields.api_key) };
        },
      };
      return new Client(
        {
          ...(fields.baseUrl !== undefined ? { baseUrl: fields.baseUrl } : {}),
          ...(timeoutMs !== undefined ? { timeoutMs } : {}),
          ...(fields.maxResponseBytes !== undefined
            ? { maxResponseBytes: fields.maxResponseBytes }
            : {}),
        },
        credentials,
      );
    },
  );
}

function parseDurationMilliseconds(value: string): number {
  let remaining = value;
  let total = 0;
  const units: Record<string, number> = {
    ns: 0.000001,
    us: 0.001,
    µs: 0.001,
    ms: 1,
    s: 1000,
    m: 60_000,
    h: 3_600_000,
  };
  while (remaining) {
    const component = /^(\d+(?:\.\d+)?)(ns|us|µs|ms|s|m|h)/.exec(remaining);
    if (!component)
      throw new TypeError(
        'Alpha Vantage timeout must be a positive Go duration',
      );
    total += Number(component[1]) * (units[component[2] ?? ''] ?? NaN);
    remaining = remaining.slice(component[0].length);
  }
  if (!Number.isSafeInteger(total) || total <= 0)
    throw new TypeError(
      'Alpha Vantage timeout must resolve to positive whole milliseconds',
    );
  return total;
}

/** Find matching ticker symbols by keyword. */
export class SearchSymbolsOperation implements Query<
  SymbolSearchInput,
  SymbolSearchOutput
> {
  /** Bind the call-time credential provider and transport. */
  constructor(private readonly client: Client) {}
  /** Return this operation's manifest contract. */
  definition(): QueryDefinition {
    return SearchSymbolsDefinition;
  }
  /** Return the selected result or its classified provider failure. */
  invoke(
    call: Call,
    input: SymbolSearchInput,
  ): Promise<QueryAttempt<SymbolSearchOutput>> {
    const empty: SymbolSearchOutput = { matches: [] };
    if (!(
      typeof input?.keywords === 'string' &&
      /[^\p{White_Space}]/u.test(input.keywords) &&
      Buffer.byteLength(input.keywords) <= 100
    ))
      return Promise.resolve(
        branch(
          call,
          'searchSymbols',
          'defect',
          empty,
          'VALIDATION',
          'keywords must contain 1 to 100 characters',
        ),
      );
    return this.client.readQuery(
      call,
      'searchSymbols',
      { function: 'SYMBOL_SEARCH', keywords: input.keywords },
      listBranches,
      empty,
      (_document, text) => decodeMatches(text),
    );
  }
}

/** Read the exchange rate for one currency pair. */
export class GetCurrencyExchangeRateOperation implements Query<
  CurrencyPairInput,
  CurrencyExchangeRateOutput
> {
  /** Bind the call-time credential provider and transport. */
  constructor(private readonly client: Client) {}
  /** Return this operation's manifest contract. */
  definition(): QueryDefinition {
    return GetCurrencyExchangeRateDefinition;
  }
  /** Return the selected result or its classified provider failure. */
  invoke(
    call: Call,
    input: CurrencyPairInput,
  ): Promise<QueryAttempt<CurrencyExchangeRateOutput>> {
    const empty: CurrencyExchangeRateOutput = {
      fromCurrency: '',
      toCurrency: '',
      rate: '',
      lastRefreshed: '',
    };
    if (!(
      typeof input?.fromCurrency === 'string' &&
      typeof input.toCurrency === 'string' &&
      /^[A-Z]{3}$/.test(input.fromCurrency) &&
      /^[A-Z]{3}$/.test(input.toCurrency)
    ))
      return Promise.resolve(
        branch(
          call,
          'getCurrencyExchangeRate',
          'defect',
          empty,
          'VALIDATION',
          'currency codes must be three uppercase letters',
        ),
      );
    return this.client.readQuery(
      call,
      'getCurrencyExchangeRate',
      {
        function: 'CURRENCY_EXCHANGE_RATE',
        from_currency: input.fromCurrency,
        to_currency: input.toCurrency,
      },
      quoteBranches,
      empty,
      (_document, text) => decodeCurrency(text),
    );
  }
}

/** Read trading venue status, optionally filtered by region. */
export class GetMarketStatusOperation implements Query<
  MarketStatusInput,
  MarketStatusOutput
> {
  /** Bind the call-time credential provider and transport. */
  constructor(private readonly client: Client) {}
  /** Return this operation's manifest contract. */
  definition(): QueryDefinition {
    return GetMarketStatusDefinition;
  }
  /** Return the selected result or its classified provider failure. */
  invoke(
    call: Call,
    input: MarketStatusInput,
  ): Promise<QueryAttempt<MarketStatusOutput>> {
    const region = input?.region ?? '';
    const empty: MarketStatusOutput = { markets: [] };
    if (!(
      typeof region === 'string' &&
      Buffer.byteLength(region) <= 100 &&
      !/[\r\n]/.test(region)
    ))
      return Promise.resolve(
        branch(
          call,
          'getMarketStatus',
          'defect',
          empty,
          'VALIDATION',
          'region is invalid',
        ),
      );
    return this.client.readQuery(
      call,
      'getMarketStatus',
      { function: 'MARKET_STATUS' },
      listBranches,
      empty,
      (_document, text) => decodeMarkets(text, region),
    );
  }
}

/** Read the US gainers, losers, and most actively traded tickers. */
export class GetTopGainersLosersOperation implements Query<
  MarketMoversInput,
  MarketMoversOutput
> {
  /** Bind the call-time credential provider and transport. */
  constructor(private readonly client: Client) {}
  /** Return this operation's manifest contract. */
  definition(): QueryDefinition {
    return GetTopGainersLosersDefinition;
  }
  /** Return the selected result or its classified provider failure. */
  invoke(
    call: Call,
    input: MarketMoversInput,
  ): Promise<QueryAttempt<MarketMoversOutput>> {
    const limit = input?.limit ?? 0;
    const empty: MarketMoversOutput = {
      lastUpdated: '',
      topGainers: [],
      topLosers: [],
      mostActivelyTraded: [],
    };
    if (!(Number.isSafeInteger(limit) && limit >= 0 && limit <= 20))
      return Promise.resolve(
        branch(
          call,
          'getTopGainersLosers',
          'defect',
          empty,
          'VALIDATION',
          'limit must be 1 to 20 or zero',
        ),
      );
    return this.client.readQuery(
      call,
      'getTopGainersLosers',
      { function: 'TOP_GAINERS_LOSERS' },
      listBranches,
      empty,
      (_document, text) => decodeMovers(text, limit),
    );
  }
}
