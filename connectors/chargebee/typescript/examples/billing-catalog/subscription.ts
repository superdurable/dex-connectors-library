// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListSubscriptionsStep,
  newGetSubscriptionStep,
  exactIntegerJSONCodec,
  type ListSubscriptionsInput,
  type GetSubscriptionInput,
  type SubscriptionStatus,
  type SubscriptionPage,
  type Connection,
  type Operations,
} from '@superdurable/connector-chargebee';

const connectionName = 'chargebee';
/** Inspect the first subscription from one page, completing immediately if the page is empty. */
export class InspectSubscriptionFlow implements Flow<ListSubscriptionsInput> {
  private readonly select = new SelectSubscription();
  private readonly complete = new ReturnSubscription();
  private readonly page;
  private readonly read;
  /** Bind the list and lookup Steps to the chargebee connection. */
  constructor(connection: Connection<Operations>) {
    this.page = newListSubscriptionsStep<ListSubscriptionsInput>({
      stepType: 'ListBillingSubscriptions',
      annotations: {
        groupId: 'chargebee',
        groupLabel: 'Chargebee',
        explanation: 'Read the requested subscription page.',
      },
      connection,
      connectionName,
      mapToOperationInput: (selection) => selection,
      listed: new StepRef('SelectBillingSubscription'),
    });
    this.read = newGetSubscriptionStep<GetSubscriptionInput>({
      stepType: 'ReadBillingSubscription',
      annotations: {
        groupId: 'chargebee',
        groupLabel: 'Chargebee',
        explanation: 'Look up the subscription selected from the page.',
      },
      connection,
      connectionName,
      mapToOperationInput: (selection) => selection,
      found: new StepRef('ReturnBillingSubscription'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptChargebeeInspectSubscription';
  }
  getSteps(): StepList<ListSubscriptionsInput> {
    return StepList.startStep(this.page).otherSteps(this.select, this.read, this.complete);
  }
}

// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Select the first subscription on the requested page."
class SelectSubscription implements Step<QueryResult<SubscriptionPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscriptionPage>>();
  getStepType(): string {
    return 'SelectBillingSubscription';
  }
  execute(_context: Context, result: QueryResult<SubscriptionPage>): StepDecision {
    const item = result.value.subscriptions?.[0];
    if (!item) return gracefulComplete();
    return goTo(new StepRef('ReadBillingSubscription'), { subscriptionId: item.id });
  }
}
// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Return the selected subscription metadata."
class ReturnSubscription implements Step<QueryResult<SubscriptionStatus>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<SubscriptionStatus>>();
  getStepType(): string {
    return 'ReturnBillingSubscription';
  }
  execute(_context: Context, result: QueryResult<SubscriptionStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}
