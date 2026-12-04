// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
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
  newListSitemapsStep,
  exactIntegerJSONCodec,
  type Connection,
  type ListSitemapsInput,
  type SitemapsPage,
} from '@superdurable/connector-google-search-console';

/** Static Dex Web connection for the Search Console example. */
export const ConnectionName = 'google-search-console';
const resultAttribute = new Attribute<SitemapsPage>('google-search-console-listSitemaps', exactIntegerJSONCodec<SitemapsPage>());

/** List sitemaps submitted for a property or sitemap index. */
export class ListSitemapsFlow implements Flow<ListSitemapsInput> {
  private readonly complete = new CompleteListSitemaps();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Search Console connection name differs');
    this.read = newListSitemapsStep<ListSitemapsInput>({
      stepType: 'CallListSitemaps',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Search Console',
        explanation: 'List sitemaps submitted for a property or sitemap index.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'GoogleSearchConsoleListSitemapsTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<ListSitemapsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteListSitemaps implements Step<QueryResult<SitemapsPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SitemapsPage>>();
  getStepType(): string {
    return 'CompleteListSitemaps';
  }
  execute(context: Context, result: QueryResult<SitemapsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
