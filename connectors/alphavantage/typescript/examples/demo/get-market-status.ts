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
  newGetMarketStatusStep,
  type Connection,
  type MarketStatusOutput,
  type MarketStatusInput,
} from '@superdurable/connector-alphavantage';

/** Static Dex Web connection name for the runnable example. */
export const ConnectionName = 'alphavantage';

/** Read trading venue status, optionally filtered by region. */
export class AlphaVantageGetMarketStatusTypeScript implements Flow<MarketStatusInput> {
  private readonly complete = new CompleteGetMarketStatus();
  private readonly read;

  /** Bind the real or scripted Alpha Vantage connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('demo requires the static alphavantage connection');
    this.read = newGetMarketStatusStep<MarketStatusInput>({
      stepType: 'GetMarketStatus',
      annotations: {
        groupId: 'alphavantage',
        groupLabel: 'Alpha Vantage',
        explanation:
          'Read trading venue status, optionally filtered by region.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string {
    return 'AlphaVantageGetMarketStatusTypeScript';
  }
  /** Register the provider and terminal Steps. */ getSteps(): StepList<MarketStatusInput> {
    return StepList.startStep<MarketStatusInput>(this.read).otherSteps(
      this.complete,
    );
  }
  /** The demo keeps no Attributes or Streams. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [] };
  }
}

// dex:group group-id:alphavantage group-label:"Alpha Vantage"
// dex:explanation text:"Complete the Flow with the selected market data."
class CompleteGetMarketStatus implements Step<QueryResult<MarketStatusOutput>> {
  getStepType(): string {
    return 'CompleteGetMarketStatus';
  }
  execute(
    _context: Context,
    result: QueryResult<MarketStatusOutput>,
  ): StepDecision {
    return gracefulComplete(result.value);
  }
}
