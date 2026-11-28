// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newListLeadsStep, type Connection, type Operations, type ListLeadsInput, type LeadsPage } from '@superdurable/connector-meta-facebook-lead-ads';

/** Static Dex Web connection for the Facebook Lead Ads example. */
export const ConnectionName = 'facebook-lead-ads';
const resultAttribute = new Attribute<LeadsPage>('facebook-lead-ads-leads-page', jsonCodec<LeadsPage>());

/** Read one page of lead IDs, form IDs, ad IDs, and creation times. */
export class FormLeadsFlow implements Flow<ListLeadsInput> {
  private readonly complete = new CompleteFormLeads();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection<Pick<Operations, 'listLeads'>>) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Facebook Lead Ads connection name differs');
    this.read = newListLeadsStep<ListLeadsInput>({
      stepType: 'CallListLeads',
      annotations: { groupId: 'provider', groupLabel: 'Facebook Lead Ads', explanation: 'Read one page of lead IDs, form IDs, ad IDs, and creation times.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, listed: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'FacebookFormLeads'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<ListLeadsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the lead page and complete the Flow."
class CompleteFormLeads implements Step<QueryResult<LeadsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<LeadsPage>>();
  getStepType(): string { return 'CompleteListLeads'; }
  execute(context: Context, result: QueryResult<LeadsPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
