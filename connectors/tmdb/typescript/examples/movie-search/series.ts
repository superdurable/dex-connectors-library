// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, goTo, gracefulComplete, type Flow, type Step, type Context, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { exactIntegerJSONCodec, newGetTVStep, newSearchTVStep, type Connection,
  type SearchTVInput, type GetTVInput, type TVSeries, type TVPage } from '@superdurable/connector-tmdb';

const ConnectionName = 'tmdb';

/** Search TMDB and fetch details for the first matching series. */
export class FindSeriesFlow implements Flow<SearchTVInput> {
  private readonly select = new SelectFirstSeries();
  private readonly complete = new ReturnSeries();
  private readonly search;
  private readonly lookup;

  constructor(connection: Connection) {
    this.search = newSearchTVStep<SearchTVInput>({
      stepType: 'SearchTV', connection, connectionName: ConnectionName, mapToOperationInput: input => input,
      annotations: { groupId: 'catalog', groupLabel: 'TMDB', explanation: 'Search for a series.' },
      searched: new StepRef('SelectFirstSeries'),
    });
    this.lookup = newGetTVStep<GetTVInput>({
      stepType: 'GetTV', connection, connectionName: ConnectionName, mapToOperationInput: input => input,
      inputCodec: exactIntegerJSONCodec<GetTVInput>(),
      annotations: { groupId: 'catalog', groupLabel: 'TMDB', explanation: 'Read series details.' },
      found: new StepRef('ReturnSeries'),
    });
  }

  getFlowType(): string { return 'TypeScriptTMDBFindSeries'; }
  getSteps(): StepList<SearchTVInput> {
    return StepList.startStep(this.search).otherSteps(this.select, this.lookup, this.complete);
  }
}

// dex:group group-id:catalog group-label:"TMDB"
// dex:explanation text:"Choose the first matching series or complete an empty search."
class SelectFirstSeries implements Step<QueryResult<TVPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<TVPage>>();
  getStepType(): string { return 'SelectFirstSeries'; }
  execute(_context: Context, result: QueryResult<TVPage>): StepDecision {
    const match = result.value.results?.[0];
    return match ? goTo(new StepRef('GetTV'), { id: match.id }) : gracefulComplete();
  }
}

// dex:group group-id:catalog group-label:"TMDB"
// dex:explanation text:"Return the selected series details."
class ReturnSeries implements Step<QueryResult<TVSeries>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<TVSeries>>();
  getStepType(): string { return 'ReturnSeries'; }
  execute(_context: Context, result: QueryResult<TVSeries>): StepDecision {
    return gracefulComplete(result.value);
  }
}
