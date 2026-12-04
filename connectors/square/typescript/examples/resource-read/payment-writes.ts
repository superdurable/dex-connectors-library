// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CancelPaymentInput,
  type CompletePaymentInput,
  type CreatePaymentInput,
  type Payment,
  type Refund,
  type RefundPaymentInput,
  type UpdatePaymentInput,
  newCreatePaymentStep,
  newUpdatePaymentStep,
  newCancelPaymentStep,
  newCompletePaymentStep,
  newRefundPaymentStep,
} from '@superdurable/connector-square';

const ConnectionName = 'square';


/** Record a cash or external Square payment using a stable idempotency key. */
export class CreatePaymentFlow implements Flow<CreatePaymentInput> {
  private readonly completed = new CreatePaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareCreatePaymentTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<CreatePaymentInput> {
    const operation = newCreatePaymentStep<CreatePaymentInput>({
      stepType: 'SquareCreatePayment',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Record a cash or external Square payment using a stable idempotency key." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class CreatePaymentCompleted implements Step<MutationResult<Payment>> {
  getStepType(): string { return 'SquareCreatePaymentCompleted'; }
  execute(context: Context, result: MutationResult<Payment>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update an approved Square payment amount with a stable idempotency key. */
export class UpdatePaymentFlow implements Flow<UpdatePaymentInput> {
  private readonly completed = new UpdatePaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareUpdatePaymentTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<UpdatePaymentInput> {
    const operation = newUpdatePaymentStep<UpdatePaymentInput>({
      stepType: 'SquareUpdatePayment',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Update an approved Square payment amount with a stable idempotency key." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class UpdatePaymentCompleted implements Step<MutationResult<Payment>> {
  getStepType(): string { return 'SquareUpdatePaymentCompleted'; }
  execute(context: Context, result: MutationResult<Payment>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Void an approved Square payment. */
export class CancelPaymentFlow implements Flow<CancelPaymentInput> {
  private readonly completed = new CancelPaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareCancelPaymentTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<CancelPaymentInput> {
    const operation = newCancelPaymentStep<CancelPaymentInput>({
      stepType: 'SquareCancelPayment',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Void an approved Square payment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      canceled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class CancelPaymentCompleted implements Step<MutationResult<Payment>> {
  getStepType(): string { return 'SquareCancelPaymentCompleted'; }
  execute(context: Context, result: MutationResult<Payment>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Capture an approved Square payment. */
export class CompletePaymentFlow implements Flow<CompletePaymentInput> {
  private readonly completed = new CompletePaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareCompletePaymentTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<CompletePaymentInput> {
    const operation = newCompletePaymentStep<CompletePaymentInput>({
      stepType: 'SquareCompletePayment',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Capture an approved Square payment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      completed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class CompletePaymentCompleted implements Step<MutationResult<Payment>> {
  getStepType(): string { return 'SquareCompletePaymentCompleted'; }
  execute(context: Context, result: MutationResult<Payment>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Refund part or all of a completed Square payment. */
export class RefundPaymentFlow implements Flow<RefundPaymentInput> {
  private readonly completed = new RefundPaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareRefundPaymentTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<RefundPaymentInput> {
    const operation = newRefundPaymentStep<RefundPaymentInput>({
      stepType: 'SquareRefundPayment',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Refund part or all of a completed Square payment." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      refunded: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class RefundPaymentCompleted implements Step<MutationResult<Refund>> {
  getStepType(): string { return 'SquareRefundPaymentCompleted'; }
  execute(context: Context, result: MutationResult<Refund>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
