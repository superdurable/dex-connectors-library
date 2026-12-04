// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { parseTree, type Node, type ParseError } from 'jsonc-parser';
import type {
  CurrencyExchangeRateOutput,
  DailySeriesOutput,
  GlobalQuoteOutput,
  MarketMover,
  MarketMoversOutput,
  MarketStatusOutput,
  SymbolSearchOutput,
} from './generated/models.js';

export class NoDataError extends Error {}

function root(text: string): Node {
  const errors: ParseError[] = [];
  const document = parseTree(text, errors, {
    disallowComments: true,
    allowTrailingComma: false,
  });
  if (!document || errors.length)
    throw new TypeError('invalid Alpha Vantage JSON');
  return document;
}

function members(object: Node, name: string): Node[] {
  if (object.type === 'null') return [];
  if (object.type !== 'object') throw new TypeError('expected provider object');
  const result: Node[] = [];
  for (const property of object.children ?? []) {
    const [key, value] = property.children ?? [];
    if (typeof key?.value !== 'string' || !value)
      throw new TypeError('invalid provider property');
    if (key.value.toLowerCase().replaceAll('ſ', 's') === name.toLowerCase())
      result.push(value);
  }
  return result;
}

function strings(object: Node, names: string[], previous?: string[]): string[] {
  return names.map((name, index) => {
    let text = previous?.[index] ?? '';
    for (const field of members(object, name)) {
      if (field.type === 'null') continue;
      if (field.type !== 'string')
        throw new TypeError('expected provider string');
      text = field.value as string;
    }
    return text;
  });
}

function rows(document: Node, key: string, names: string[]): string[][] {
  // Go decodes repeated array members into the same backing slice.
  const backing: string[][] = [];
  let selected: string[][] | undefined;
  for (const array of members(document, key)) {
    if (array.type === 'null') {
      selected = undefined;
      backing.length = 0;
      continue;
    }
    if (array.type !== 'array') throw new TypeError('expected provider array');
    const entries = array.children ?? [];
    if (!entries.length) backing.length = 0;
    selected = entries.map((entry, i) => {
      const row = strings(entry, names, backing[i]);
      backing[i] = row;
      return row;
    });
  }
  if (!selected || selected.some((row) => row.some((value) => !value)))
    throw new TypeError('missing or incomplete provider rows');
  return selected;
}

export function decodeMatches(text: string): SymbolSearchOutput {
  return {
    matches: rows(root(text), 'bestMatches', [
      '1. symbol',
      '2. name',
      '4. region',
    ]).map(([symbol, name, region]) => ({
      symbol: symbol!,
      name: name!,
      region: region!,
    })),
  };
}
export function decodeCurrency(text: string): CurrencyExchangeRateOutput {
  const names = [
    '1. From_Currency Code',
    '3. To_Currency Code',
    '5. Exchange Rate',
    '6. Last Refreshed',
  ];
  let values = ['', '', '', ''];
  for (const rate of members(root(text), 'Realtime Currency Exchange Rate'))
    values = strings(rate, names, values);
  if (values.slice(0, 3).every((value) => !value)) throw new NoDataError();
  if (values.some((value) => !value))
    throw new TypeError('incomplete exchange rate');
  return {
    fromCurrency: values[0]!,
    toCurrency: values[1]!,
    rate: values[2]!,
    lastRefreshed: values[3]!,
  };
}
export function decodeMarkets(
  text: string,
  selectedRegion: string,
): MarketStatusOutput {
  const markets = rows(root(text), 'markets', [
    'market_type',
    'region',
    'primary_exchanges',
    'current_status',
  ]).filter((row) => !selectedRegion || row[1] === selectedRegion);
  return {
    markets: markets.map(
      ([marketType, region, primaryExchanges, currentStatus]) => ({
        marketType: marketType!,
        region: region!,
        primaryExchanges: primaryExchanges!,
        currentStatus: currentStatus!,
      }),
    ),
  };
}
export function decodeMovers(text: string, limit: number): MarketMoversOutput {
  const document = root(text);
  const [lastUpdated] = strings(document, ['last_updated']);
  if (!lastUpdated) throw new TypeError('missing update timestamp');
  function movers(key: string): MarketMover[] {
    const entries = rows(document, key, ['ticker', 'price']);
    return entries
      .slice(0, limit || entries.length)
      .map(([ticker, price]) => ({ ticker: ticker!, price: price! }));
  }
  return {
    lastUpdated,
    topGainers: movers('top_gainers'),
    topLosers: movers('top_losers'),
    mostActivelyTraded: movers('most_actively_traded'),
  };
}

export function decodeQuote(text: string): GlobalQuoteOutput {
  const names = ['01. symbol', '05. price', '07. latest trading day'];
  let values = ['', '', ''];
  for (const quote of members(root(text), 'Global Quote'))
    values = strings(quote, names, values);
  if (values.every((value) => !value)) throw new NoDataError();
  if (values.some((value) => !value)) throw new TypeError('incomplete quote');
  return {
    symbol: values[0]!,
    price: values[1]!,
    latestTradingDay: values[2]!,
  };
}

export function decodeDaily(text: string, symbol: string): DailySeriesOutput {
  const dates = new Map<string, string[]>();
  const names = ['1. open', '2. high', '3. low', '4. close', '5. volume'];
  for (const series of members(root(text), 'Time Series (Daily)')) {
    if (series.type === 'null') {
      dates.clear();
      continue;
    }
    if (series.type !== 'object')
      throw new TypeError('expected provider series');
    for (const property of series.children ?? []) {
      const [key, value] = property.children ?? [];
      if (typeof key?.value !== 'string' || !value)
        throw new TypeError('invalid date field');
      dates.set(key.value, strings(value, names));
    }
  }
  if (!dates.size) throw new NoDataError();
  const days = [...dates]
    .sort(([a], [b]) => Buffer.compare(Buffer.from(b), Buffer.from(a)))
    .map(([date, values]) => {
      if (values.some((value) => !value))
        throw new TypeError('incomplete daily prices');
      return {
        date,
        open: values[0]!,
        high: values[1]!,
        low: values[2]!,
        close: values[3]!,
        volume: values[4]!,
      };
    });
  return { symbol, days };
}
