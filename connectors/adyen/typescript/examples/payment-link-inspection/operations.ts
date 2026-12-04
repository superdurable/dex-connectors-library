// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, jsonCodec, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  exactIntegerJSONCodec,
  newLookupCardBrandsByBINStep,
  type LookupCardBrandsByBINInput,
  type CardBrands,
  newCapturePaymentStep,
  type PaymentModificationInput,
  type PaymentModificationReceipt,
  newCancelPaymentStep,
  type PaymentReferenceModificationInput,
  newRefundPaymentStep,
  newReversePaymentStep,
  newUpdateAuthorisedAmountStep,
  newListPaymentMethodsStep,
  type ListPaymentMethodsInput,
  type PaymentMethodPage,
  newCreatePaymentLinkStep,
  type CreatePaymentLinkInput,
  type CreatedPaymentLink,
  newExpirePaymentLinkStep,
  type ExpirePaymentLinkInput,
  type PaymentLinkStatus,
} from '@superdurable/connector-adyen';

const ConnectionName = 'adyen';


/** Look up the supported schemes for a six-digit issuer BIN. */
export class LookupCardBrandsByBINFlow implements Flow<LookupCardBrandsByBINInput> {
  private readonly completed = new LookupCardBrandsByBINCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AdyenLookupCardBrandsByBINTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<LookupCardBrandsByBINInput> {
    const operation = newLookupCardBrandsByBINStep<LookupCardBrandsByBINInput>({
      stepType: 'AdyenLookupCardBrandsByBIN',
      annotations: { groupId: 'adyen', groupLabel: 'Adyen',
        explanation: 'Look up the supported schemes for a six-digit issuer BIN.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adyen group-label:"Adyen"
// dex:explanation text:"Return the found result."
class LookupCardBrandsByBINCompleted implements Step<QueryResult<CardBrands>> {
  readonly inputCodec = jsonCodec<QueryResult<CardBrands>>();
  getStepType(): string { return 'AdyenLookupCardBrandsByBINCompleted'; }
  execute(_context: Context, result: QueryResult<CardBrands>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Request capture of an authorized payment. */
export class CapturePaymentFlow implements Flow<PaymentModificationInput> {
  private readonly completed = new CapturePaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AdyenCapturePaymentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PaymentModificationInput> {
    const operation = newCapturePaymentStep<PaymentModificationInput>({
      stepType: 'AdyenCapturePayment',
      inputCodec: exactIntegerJSONCodec<PaymentModificationInput>(),
      annotations: { groupId: 'adyen', groupLabel: 'Adyen',
        explanation: 'Request capture of an authorized payment.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      received: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adyen group-label:"Adyen"
// dex:explanation text:"Return the received result."
class CapturePaymentCompleted implements Step<MutationResult<PaymentModificationReceipt>> {
  readonly inputCodec = jsonCodec<MutationResult<PaymentModificationReceipt>>();
  getStepType(): string { return 'AdyenCapturePaymentCompleted'; }
  execute(_context: Context, result: MutationResult<PaymentModificationReceipt>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Request cancellation of an authorized payment. */
export class CancelPaymentFlow implements Flow<PaymentReferenceModificationInput> {
  private readonly completed = new CancelPaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AdyenCancelPaymentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PaymentReferenceModificationInput> {
    const operation = newCancelPaymentStep<PaymentReferenceModificationInput>({
      stepType: 'AdyenCancelPayment',
      annotations: { groupId: 'adyen', groupLabel: 'Adyen',
        explanation: 'Request cancellation of an authorized payment.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      received: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adyen group-label:"Adyen"
// dex:explanation text:"Return the received result."
class CancelPaymentCompleted implements Step<MutationResult<PaymentModificationReceipt>> {
  readonly inputCodec = jsonCodec<MutationResult<PaymentModificationReceipt>>();
  getStepType(): string { return 'AdyenCancelPaymentCompleted'; }
  execute(_context: Context, result: MutationResult<PaymentModificationReceipt>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Request a refund for a captured payment. */
export class RefundPaymentFlow implements Flow<PaymentModificationInput> {
  private readonly completed = new RefundPaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AdyenRefundPaymentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PaymentModificationInput> {
    const operation = newRefundPaymentStep<PaymentModificationInput>({
      stepType: 'AdyenRefundPayment',
      inputCodec: exactIntegerJSONCodec<PaymentModificationInput>(),
      annotations: { groupId: 'adyen', groupLabel: 'Adyen',
        explanation: 'Request a refund for a captured payment.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      received: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adyen group-label:"Adyen"
// dex:explanation text:"Return the received result."
class RefundPaymentCompleted implements Step<MutationResult<PaymentModificationReceipt>> {
  readonly inputCodec = jsonCodec<MutationResult<PaymentModificationReceipt>>();
  getStepType(): string { return 'AdyenRefundPaymentCompleted'; }
  execute(_context: Context, result: MutationResult<PaymentModificationReceipt>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Request reversal of a payment. */
export class ReversePaymentFlow implements Flow<PaymentReferenceModificationInput> {
  private readonly completed = new ReversePaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AdyenReversePaymentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PaymentReferenceModificationInput> {
    const operation = newReversePaymentStep<PaymentReferenceModificationInput>({
      stepType: 'AdyenReversePayment',
      annotations: { groupId: 'adyen', groupLabel: 'Adyen',
        explanation: 'Request reversal of a payment.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      received: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adyen group-label:"Adyen"
// dex:explanation text:"Return the received result."
class ReversePaymentCompleted implements Step<MutationResult<PaymentModificationReceipt>> {
  readonly inputCodec = jsonCodec<MutationResult<PaymentModificationReceipt>>();
  getStepType(): string { return 'AdyenReversePaymentCompleted'; }
  execute(_context: Context, result: MutationResult<PaymentModificationReceipt>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set the new amount of an authorized payment. */
export class UpdateAuthorisedAmountFlow implements Flow<PaymentModificationInput> {
  private readonly completed = new UpdateAuthorisedAmountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AdyenUpdateAuthorisedAmountTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<PaymentModificationInput> {
    const operation = newUpdateAuthorisedAmountStep<PaymentModificationInput>({
      stepType: 'AdyenUpdateAuthorisedAmount',
      inputCodec: exactIntegerJSONCodec<PaymentModificationInput>(),
      annotations: { groupId: 'adyen', groupLabel: 'Adyen',
        explanation: 'Set the new amount of an authorized payment.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      received: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adyen group-label:"Adyen"
// dex:explanation text:"Return the received result."
class UpdateAuthorisedAmountCompleted implements Step<MutationResult<PaymentModificationReceipt>> {
  readonly inputCodec = jsonCodec<MutationResult<PaymentModificationReceipt>>();
  getStepType(): string { return 'AdyenUpdateAuthorisedAmountCompleted'; }
  execute(_context: Context, result: MutationResult<PaymentModificationReceipt>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List the methods available for a proposed payment. */
export class ListPaymentMethodsFlow implements Flow<ListPaymentMethodsInput> {
  private readonly completed = new ListPaymentMethodsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AdyenListPaymentMethodsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPaymentMethodsInput> {
    const operation = newListPaymentMethodsStep<ListPaymentMethodsInput>({
      stepType: 'AdyenListPaymentMethods',
      inputCodec: exactIntegerJSONCodec<ListPaymentMethodsInput>(),
      annotations: { groupId: 'adyen', groupLabel: 'Adyen',
        explanation: 'List the methods available for a proposed payment.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adyen group-label:"Adyen"
// dex:explanation text:"Return the listed result."
class ListPaymentMethodsCompleted implements Step<QueryResult<PaymentMethodPage>> {
  readonly inputCodec = jsonCodec<QueryResult<PaymentMethodPage>>();
  getStepType(): string { return 'AdyenListPaymentMethodsCompleted'; }
  execute(_context: Context, result: QueryResult<PaymentMethodPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a hosted Adyen payment link. */
export class CreatePaymentLinkFlow implements Flow<CreatePaymentLinkInput> {
  private readonly completed = new CreatePaymentLinkCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AdyenCreatePaymentLinkTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreatePaymentLinkInput> {
    const operation = newCreatePaymentLinkStep<CreatePaymentLinkInput>({
      stepType: 'AdyenCreatePaymentLink',
      inputCodec: exactIntegerJSONCodec<CreatePaymentLinkInput>(),
      annotations: { groupId: 'adyen', groupLabel: 'Adyen',
        explanation: 'Create a hosted Adyen payment link.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adyen group-label:"Adyen"
// dex:explanation text:"Return the created result."
class CreatePaymentLinkCompleted implements Step<MutationResult<CreatedPaymentLink>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CreatedPaymentLink>>();
  getStepType(): string { return 'AdyenCreatePaymentLinkCompleted'; }
  execute(_context: Context, result: MutationResult<CreatedPaymentLink>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Set an existing payment link to expired. */
export class ExpirePaymentLinkFlow implements Flow<ExpirePaymentLinkInput> {
  private readonly completed = new ExpirePaymentLinkCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'AdyenExpirePaymentLinkTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ExpirePaymentLinkInput> {
    const operation = newExpirePaymentLinkStep<ExpirePaymentLinkInput>({
      stepType: 'AdyenExpirePaymentLink',
      annotations: { groupId: 'adyen', groupLabel: 'Adyen',
        explanation: 'Set an existing payment link to expired.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      expired: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:adyen group-label:"Adyen"
// dex:explanation text:"Return the expired result."
class ExpirePaymentLinkCompleted implements Step<MutationResult<PaymentLinkStatus>> {
  readonly inputCodec = jsonCodec<MutationResult<PaymentLinkStatus>>();
  getStepType(): string { return 'AdyenExpirePaymentLinkCompleted'; }
  execute(_context: Context, result: MutationResult<PaymentLinkStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}
