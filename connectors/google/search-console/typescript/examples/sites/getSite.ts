// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute,
  StepList,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetSiteStep,
  type Connection,
  type GetSiteInput,
  type Site,
} from '@superdurable/connector-google-search-console';

/** Static Dex Web connection for the Search Console example. */
export const ConnectionName = 'google-search-console';
const resultAttribute = new Attribute<Site>('google-search-console-getSite', jsonCodec<Site>());

/** Get the permission level for one property. */
export class GetSiteFlow implements Flow<GetSiteInput> {
  private readonly complete = new CompleteGetSite();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName)
      throw new TypeError('Search Console connection name differs');
    this.read = newGetSiteStep<GetSiteInput>({
      stepType: 'CallGetSite',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Search Console',
        explanation: 'Get the permission level for one property.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'GoogleSearchConsoleGetSiteTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<GetSiteInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the query result and complete the Flow."
class CompleteGetSite implements Step<QueryResult<Site>> {
  readonly inputCodec = jsonCodec<QueryResult<Site>>();
  getStepType(): string {
    return 'CompleteGetSite';
  }
  execute(context: Context, result: QueryResult<Site>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
