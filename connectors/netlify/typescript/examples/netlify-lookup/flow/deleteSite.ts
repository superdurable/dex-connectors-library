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
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newDeleteSiteStep,
  type Connection,
  type DeleteSiteInput,
  type DeletedSite,
} from '@superdurable/connector-netlify';

/** Static Dex Web connection for the Netlify example. */
export const ConnectionName = 'netlify';
const resultAttribute = new Attribute<DeletedSite>('netlify-typescript-deleteSite', jsonCodec<DeletedSite>());

/** Delete the selected Netlify site. */
export class DeleteSiteFlow implements Flow<DeleteSiteInput> {
  private readonly complete = new CompleteDeleteSite();
  private readonly operationStep;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Netlify connection name differs');
    this.operationStep = newDeleteSiteStep<DeleteSiteInput>({
      stepType: 'CallDeleteSite',
      annotations: {
        groupId: 'provider',
        groupLabel: 'Netlify',
        explanation: 'Delete the selected Netlify site.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string {
    return 'NetlifyDeleteSiteTypeScript';
  }
  /** Register the provider and completion Steps. */ getSteps(): StepList<DeleteSiteInput> {
    return StepList.startStep(this.operationStep).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema {
    return { attributes: [resultAttribute] };
  }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the mutation result and complete the Flow."
class CompleteDeleteSite implements Step<MutationResult<DeletedSite>> {
  readonly inputCodec = jsonCodec<MutationResult<DeletedSite>>();
  getStepType(): string {
    return 'CompleteDeleteSite';
  }
  execute(context: Context, result: MutationResult<DeletedSite>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
