// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  newGetPayoutBatchStep,
  type GetPayoutBatchInput,
  type PayoutBatch,
  newGetPayoutItemStep,
  type GetPayoutItemInput,
  type PayoutItem,
  newCreatePayoutBatchStep,
  type CreatePayoutBatchInput,
  newCancelPayoutItemStep,
  type CancelPayoutItemInput,
} from '@superdurable/connector-paypal';

const ConnectionName = 'paypal';


/** Read a payout batch and one page of items. */
export class GetPayoutBatchFlow implements Flow<GetPayoutBatchInput> {
  private readonly completed = new GetPayoutBatchCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PayPalGetPayoutBatchTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetPayoutBatchInput> {
    const operation = newGetPayoutBatchStep<GetPayoutBatchInput>({
      stepType: 'PayPalGetPayoutBatch',
      annotations: { groupId: 'paypal-payouts', groupLabel: 'PayPal Payouts',
        explanation: 'Read a payout batch and one page of items.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paypal-payouts group-label:"PayPal Payouts"
// dex:explanation text:"Return the found result."
class GetPayoutBatchCompleted implements Step<QueryResult<PayoutBatch>> {
  readonly inputCodec = jsonCodec<QueryResult<PayoutBatch>>();
  getStepType(): string { return 'PayPalGetPayoutBatchCompleted'; }
  execute(_context: Context, result: QueryResult<PayoutBatch>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read the status of one payout item by ID. */
export class GetPayoutItemFlow implements Flow<GetPayoutItemInput> {
  private readonly completed = new GetPayoutItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PayPalGetPayoutItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetPayoutItemInput> {
    const operation = newGetPayoutItemStep<GetPayoutItemInput>({
      stepType: 'PayPalGetPayoutItem',
      annotations: { groupId: 'paypal-payouts', groupLabel: 'PayPal Payouts',
        explanation: 'Read the status of one payout item by ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paypal-payouts group-label:"PayPal Payouts"
// dex:explanation text:"Return the found result."
class GetPayoutItemCompleted implements Step<QueryResult<PayoutItem>> {
  readonly inputCodec = jsonCodec<QueryResult<PayoutItem>>();
  getStepType(): string { return 'PayPalGetPayoutItemCompleted'; }
  execute(_context: Context, result: QueryResult<PayoutItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a payout batch with the stable sender batch ID. */
export class CreatePayoutBatchFlow implements Flow<CreatePayoutBatchInput> {
  private readonly completed = new CreatePayoutBatchCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PayPalCreatePayoutBatchTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreatePayoutBatchInput> {
    const operation = newCreatePayoutBatchStep<CreatePayoutBatchInput>({
      stepType: 'PayPalCreatePayoutBatch',
      annotations: { groupId: 'paypal-payouts', groupLabel: 'PayPal Payouts',
        explanation: 'Create a payout batch with the stable sender batch ID.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paypal-payouts group-label:"PayPal Payouts"
// dex:explanation text:"Return the created result."
class CreatePayoutBatchCompleted implements Step<MutationResult<PayoutBatch>> {
  readonly inputCodec = jsonCodec<MutationResult<PayoutBatch>>();
  getStepType(): string { return 'PayPalCreatePayoutBatchCompleted'; }
  execute(_context: Context, result: MutationResult<PayoutBatch>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Cancel the specified unclaimed payout item. */
export class CancelPayoutItemFlow implements Flow<CancelPayoutItemInput> {
  private readonly completed = new CancelPayoutItemCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'PayPalCancelPayoutItemTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CancelPayoutItemInput> {
    const operation = newCancelPayoutItemStep<CancelPayoutItemInput>({
      stepType: 'PayPalCancelPayoutItem',
      annotations: { groupId: 'paypal-payouts', groupLabel: 'PayPal Payouts',
        explanation: 'Cancel the specified unclaimed payout item.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      canceled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paypal-payouts group-label:"PayPal Payouts"
// dex:explanation text:"Return the canceled result."
class CancelPayoutItemCompleted implements Step<MutationResult<PayoutItem>> {
  readonly inputCodec = jsonCodec<MutationResult<PayoutItem>>();
  getStepType(): string { return 'PayPalCancelPayoutItemCompleted'; }
  execute(_context: Context, result: MutationResult<PayoutItem>): StepDecision {
    return gracefulComplete(result.value);
  }
}
