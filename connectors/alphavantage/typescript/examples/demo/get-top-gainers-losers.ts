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
  newGetTopGainersLosersStep,
  type Connection,
  type MarketMoversOutput,
  type MarketMoversInput,
} from '@superdurable/connector-alphavantage';

/** Static Dex Web connection name for the runnable example. */
export const ConnectionName = 'alphavantage';

/** Read the US gainers, losers, and most actively traded tickers. */
export class AlphaVantageGetTopGainersLosersTypeScript implements Flow<MarketMoversInput> {
  private readonly complete = new CompleteGetTopGainersLosers();
  private readonly read;

  /** Bind the real or scripted Alpha Vantage connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('demo requires the static alphavantage connection');
    this.read = newGetTopGainersLosersStep<MarketMoversInput>({
      stepType: 'GetTopGainersLosers',
      annotations: {
        groupId: 'alphavantage',
        groupLabel: 'Alpha Vantage',
        explanation:
          'Read the US gainers, losers, and most actively traded tickers.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string {
    return 'AlphaVantageGetTopGainersLosersTypeScript';
  }
  /** Register the provider and terminal Steps. */ getSteps(): StepList<MarketMoversInput> {
    return StepList.startStep<MarketMoversInput>(this.read).otherSteps(
      this.complete,
    );
  }
  /** The demo keeps no Attributes or Streams. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [] };
  }
}

// dex:group group-id:alphavantage group-label:"Alpha Vantage"
// dex:explanation text:"Complete the Flow with the selected market data."
class CompleteGetTopGainersLosers implements Step<
  QueryResult<MarketMoversOutput>
> {
  getStepType(): string {
    return 'CompleteGetTopGainersLosers';
  }
  execute(
    _context: Context,
    result: QueryResult<MarketMoversOutput>,
  ): StepDecision {
    return gracefulComplete(result.value);
  }
}
