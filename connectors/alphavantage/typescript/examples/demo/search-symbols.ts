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
  newSearchSymbolsStep,
  type Connection,
  type SymbolSearchOutput,
  type SymbolSearchInput,
} from '@superdurable/connector-alphavantage';

/** Static Dex Web connection name for the runnable example. */
export const ConnectionName = 'alphavantage';

/** Find matching ticker symbols by keyword. */
export class AlphaVantageSearchSymbolsTypeScript implements Flow<SymbolSearchInput> {
  private readonly complete = new CompleteSearchSymbols();
  private readonly read;

  /** Bind the real or scripted Alpha Vantage connection. */
  constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('demo requires the static alphavantage connection');
    this.read = newSearchSymbolsStep<SymbolSearchInput>({
      stepType: 'SearchSymbols',
      annotations: {
        groupId: 'alphavantage',
        groupLabel: 'Alpha Vantage',
        explanation: 'Find matching ticker symbols by keyword.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }

  /** Return the stable Flow identity. */ getFlowType(): string {
    return 'AlphaVantageSearchSymbolsTypeScript';
  }
  /** Register the provider and terminal Steps. */ getSteps(): StepList<SymbolSearchInput> {
    return StepList.startStep<SymbolSearchInput>(this.read).otherSteps(
      this.complete,
    );
  }
  /** The demo keeps no Attributes or Streams. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [] };
  }
}

// dex:group group-id:alphavantage group-label:"Alpha Vantage"
// dex:explanation text:"Complete the Flow with the selected market data."
class CompleteSearchSymbols implements Step<QueryResult<SymbolSearchOutput>> {
  getStepType(): string {
    return 'CompleteSearchSymbols';
  }
  execute(
    _context: Context,
    result: QueryResult<SymbolSearchOutput>,
  ): StepDecision {
    return gracefulComplete(result.value);
  }
}
