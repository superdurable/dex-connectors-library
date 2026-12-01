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
} from '@superdurable/connector-netlify';

/** Static Dex Web connection for the Netlify example. */
export const ConnectionName = 'netlify';
const resultAttribute = new Attribute<Site>('netlify-typescript-getSite', jsonCodec<Site>());

/** Read a Netlify site by project ID. */
export class GetSiteFlow implements Flow<GetSiteInput> {
  private readonly complete = new CompleteGetSite();
  private readonly operationStep;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Netlify connection name differs');
    this.operationStep = newGetSiteStep<GetSiteInput>({
      stepType: 'CallGetSite',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Netlify',
        explanation: 'Read a Netlify site by project ID.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'NetlifyGetSiteTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<GetSiteInput> {
    return StepList.startStep(this.operationStep).otherSteps(this.complete);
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
