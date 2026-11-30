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
  newGetTimeSeriesDailyStep,
  type Connection,
  type DailySeriesOutput,
  type StockInput,
} from '@superdurable/connector-alphavantage';

/** Static Dex Web connection name for the runnable example. */
export const ConnectionName = 'alphavantage';

/** Read compact daily prices for the requested ticker. */
export class AlphaVantageGetTimeSeriesDailyTypeScript implements Flow<StockInput> {
  private readonly complete = new CompleteGetTimeSeriesDaily();
  private readonly read;

  /** Bind the real or scripted Alpha Vantage connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('demo requires the static alphavantage connection');
    this.read = newGetTimeSeriesDailyStep<StockInput>({
      stepType: 'GetTimeSeriesDaily',
      annotations: {
        groupId: 'alphavantage',
        groupLabel: 'Alpha Vantage',
        explanation: 'Read compact daily prices for the requested ticker.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string {
    return 'AlphaVantageGetTimeSeriesDailyTypeScript';
  }
  /** Register the provider and terminal Steps. */ getSteps(): StepList<StockInput> {
    return StepList.startStep<StockInput>(this.read).otherSteps(
      this.complete,
    );
  }
  /** The demo keeps no Attributes or Streams. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [] };
  }
}

// dex:group group-id:alphavantage group-label:"Alpha Vantage"
// dex:explanation text:"Complete the Flow with the selected market data."
class CompleteGetTimeSeriesDaily implements Step<QueryResult<DailySeriesOutput>> {
  getStepType(): string {
    return 'CompleteGetTimeSeriesDaily';
  }
  execute(
    _context: Context,
    result: QueryResult<DailySeriesOutput>,
  ): StepDecision {
    return gracefulComplete(result.value);
  }
}
