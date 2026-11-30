// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetCurrencyExchangeRateStep,
  type Connection,
  type CurrencyExchangeRateOutput,
  type CurrencyPairInput,
} from '@superdurable/connector-alphavantage';

/** Static Dex Web connection name for the runnable example. */
export const ConnectionName = 'alphavantage';

/** Read the exchange rate for one currency pair. */
export class AlphaVantageGetCurrencyExchangeRateTypeScript implements Flow<CurrencyPairInput> {
  private readonly complete = new CompleteGetCurrencyExchangeRate();
  private readonly read;

  /** Bind the real or scripted Alpha Vantage connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('demo requires the static alphavantage connection');
    this.read = newGetCurrencyExchangeRateStep<CurrencyPairInput>({
      stepType: 'GetCurrencyExchangeRate',
      annotations: {
        groupId: 'alphavantage',
        groupLabel: 'Alpha Vantage',
        explanation: 'Read the exchange rate for one currency pair.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string {
    return 'AlphaVantageGetCurrencyExchangeRateTypeScript';
  }
  /** Register the provider and terminal Steps. */ getSteps(): StepList<CurrencyPairInput> {
    return StepList.startStep<CurrencyPairInput>(this.read).otherSteps(
      this.complete,
    );
  }
  /** The demo keeps no Attributes or Streams. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [] };
  }
}

// dex:group group-id:alphavantage group-label:"Alpha Vantage"
// dex:explanation text:"Complete the Flow with the selected market data."
class CompleteGetCurrencyExchangeRate implements Step<
  QueryResult<CurrencyExchangeRateOutput>
> {
  getStepType(): string {
    return 'CompleteGetCurrencyExchangeRate';
  }
  execute(
    _context: Context,
    result: QueryResult<CurrencyExchangeRateOutput>,
  ): StepDecision {
    return gracefulComplete(result.value);
  }
}
