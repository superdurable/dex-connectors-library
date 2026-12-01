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
  newGetSitemapStep,
  exactIntegerJSONCodec,
  type Connection,
  type GetSitemapInput,
  type Sitemap,
} from '@superdurable/connector-google-search-console';

/** Static Dex Web connection for the Search Console example. */
export const ConnectionName = 'google-search-console';
const resultAttribute = new Attribute<Sitemap>('google-search-console-getSitemap', exactIntegerJSONCodec<Sitemap>());

/** Read processing metadata for one submitted sitemap. */
export class GetSitemapFlow implements Flow<GetSitemapInput> {
  private readonly complete = new CompleteGetSitemap();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Search Console connection name differs');
    this.read = newGetSitemapStep<GetSitemapInput>({
      stepType: 'CallGetSitemap',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Search Console',
        explanation: 'Read processing metadata for one submitted sitemap.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'GoogleSearchConsoleGetSitemapTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<GetSitemapInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteGetSitemap implements Step<QueryResult<Sitemap>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Sitemap>>();
  getStepType(): string {
    return 'CompleteGetSitemap';
  }
  execute(context: Context, result: QueryResult<Sitemap>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
