// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, goTo, gracefulComplete, type Flow, type Step, type Context, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { exactIntegerJSONCodec, newGetPersonStep, newSearchPeopleStep, type Connection,
  type SearchPeopleInput, type GetPersonInput, type Person, type PeoplePage } from '@superdurable/connector-tmdb';

const ConnectionName = 'tmdb';

/** Search TMDB and fetch details for the first matching person. */
export class FindPersonFlow implements Flow<SearchPeopleInput> {
  private readonly select = new SelectFirstPerson();
  private readonly complete = new ReturnPerson();
  private readonly search;
  private readonly lookup;

  constructor(connection: Connection) {
    this.search = newSearchPeopleStep<SearchPeopleInput>({
      stepType: 'SearchPeople', connection, connectionName: ConnectionName, mapToOperationInput: input => input,
      annotations: { groupId: 'catalog', groupLabel: 'TMDB', explanation: 'Search for a person.' },
      searched: new StepRef('SelectFirstPerson'),
    });
    this.lookup = newGetPersonStep<GetPersonInput>({
      stepType: 'GetPerson', connection, connectionName: ConnectionName, mapToOperationInput: input => input,
      inputCodec: exactIntegerJSONCodec<GetPersonInput>(),
      annotations: { groupId: 'catalog', groupLabel: 'TMDB', explanation: 'Read person details.' },
      found: new StepRef('ReturnPerson'),
    });
  }

  getFlowType(): string { return 'TypeScriptTMDBFindPerson'; }
  getSteps(): StepList<SearchPeopleInput> {
    return StepList.startStep(this.search).otherSteps(this.select, this.lookup, this.complete);
  }
}

// dex:group group-id:catalog group-label:"TMDB"
// dex:explanation text:"Choose the first matching person or complete an empty search."
class SelectFirstPerson implements Step<QueryResult<PeoplePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PeoplePage>>();
  getStepType(): string { return 'SelectFirstPerson'; }
  execute(_context: Context, result: QueryResult<PeoplePage>): StepDecision {
    const match = result.value.results?.[0];
    return match ? goTo(new StepRef('GetPerson'), { id: match.id }) : gracefulComplete();
  }
}

// dex:group group-id:catalog group-label:"TMDB"
// dex:explanation text:"Return the selected person details."
class ReturnPerson implements Step<QueryResult<Person>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Person>>();
  getStepType(): string { return 'ReturnPerson'; }
  execute(_context: Context, result: QueryResult<Person>): StepDecision {
    return gracefulComplete(result.value);
  }
}
