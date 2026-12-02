// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCancelPaymentLinkStep,
  newCapturePaymentStep,
  newCreateNormalRefundStep,
  newCreateOrderStep,
  newCreatePaymentLinkStep,
  newGetOrderStep,
  newGetPaymentLinkStep,
  newGetRefundStep,
  newListOrdersStep,
  newListPaymentLinksStep,
  newListPaymentsStep,
  newListRefundsStep,
  type CancelPaymentLinkInput,
  type CapturePaymentInput,
  type Connection,
  type CreateNormalRefundInput,
  type CreateOrderInput,
  type CreatePaymentLinkInput,
  type GetOrderInput,
  type GetPaymentLinkInput,
  type GetRefundInput,
  type ListOrdersInput,
  type ListPaymentLinksInput,
  type ListPaymentsInput,
  type ListRefundsInput,
  type OrderPage,
  type OrderSummary,
  type PaymentLinkPage,
  type PaymentLinkSummary,
  type PaymentPage,
  type PaymentStatus,
  type RefundPage,
  type RefundStatus,
} from '@superdurable/connector-razorpay';

const ConnectionName = 'razorpay';


/** List standard payment links. */
export class ListPaymentLinksFlow implements Flow<ListPaymentLinksInput> {
  private readonly completed = new ListPaymentLinksCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayListPaymentLinksTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPaymentLinksInput> {
    const operation = newListPaymentLinksStep<ListPaymentLinksInput>({
      stepType: 'RazorpayListPaymentLinks',
      inputCodec: exactIntegerJSONCodec<ListPaymentLinksInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "List standard payment links." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the listed result."
class ListPaymentLinksCompleted implements Step<QueryResult<PaymentLinkPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PaymentLinkPage>>();
  getStepType(): string { return 'RazorpayListPaymentLinksCompleted'; }
  execute(_context: Context, result: QueryResult<PaymentLinkPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one standard payment link. */
export class GetPaymentLinkFlow implements Flow<GetPaymentLinkInput> {
  private readonly completed = new GetPaymentLinkCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayGetPaymentLinkTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetPaymentLinkInput> {
    const operation = newGetPaymentLinkStep<GetPaymentLinkInput>({
      stepType: 'RazorpayGetPaymentLink',
      inputCodec: exactIntegerJSONCodec<GetPaymentLinkInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "Read one standard payment link." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the found result."
class GetPaymentLinkCompleted implements Step<QueryResult<PaymentLinkSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PaymentLinkSummary>>();
  getStepType(): string { return 'RazorpayGetPaymentLinkCompleted'; }
  execute(_context: Context, result: QueryResult<PaymentLinkSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a standard payment link without notifications. */
export class CreatePaymentLinkFlow implements Flow<CreatePaymentLinkInput> {
  private readonly completed = new CreatePaymentLinkCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayCreatePaymentLinkTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreatePaymentLinkInput> {
    const operation = newCreatePaymentLinkStep<CreatePaymentLinkInput>({
      stepType: 'RazorpayCreatePaymentLink',
      inputCodec: exactIntegerJSONCodec<CreatePaymentLinkInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "Create a standard payment link without notifications." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the created result."
class CreatePaymentLinkCompleted implements Step<MutationResult<PaymentLinkSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PaymentLinkSummary>>();
  getStepType(): string { return 'RazorpayCreatePaymentLinkCompleted'; }
  execute(_context: Context, result: MutationResult<PaymentLinkSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Cancel one standard payment link. */
export class CancelPaymentLinkFlow implements Flow<CancelPaymentLinkInput> {
  private readonly completed = new CancelPaymentLinkCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayCancelPaymentLinkTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CancelPaymentLinkInput> {
    const operation = newCancelPaymentLinkStep<CancelPaymentLinkInput>({
      stepType: 'RazorpayCancelPaymentLink',
      inputCodec: exactIntegerJSONCodec<CancelPaymentLinkInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "Cancel one standard payment link." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      cancelled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the cancelled result."
class CancelPaymentLinkCompleted implements Step<MutationResult<PaymentLinkSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PaymentLinkSummary>>();
  getStepType(): string { return 'RazorpayCancelPaymentLinkCompleted'; }
  execute(_context: Context, result: MutationResult<PaymentLinkSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List a page of refunds. */
export class ListRefundsFlow implements Flow<ListRefundsInput> {
  private readonly completed = new ListRefundsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayListRefundsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListRefundsInput> {
    const operation = newListRefundsStep<ListRefundsInput>({
      stepType: 'RazorpayListRefunds',
      inputCodec: exactIntegerJSONCodec<ListRefundsInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "List a page of refunds." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the listed result."
class ListRefundsCompleted implements Step<QueryResult<RefundPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<RefundPage>>();
  getStepType(): string { return 'RazorpayListRefundsCompleted'; }
  execute(_context: Context, result: QueryResult<RefundPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one refund. */
export class GetRefundFlow implements Flow<GetRefundInput> {
  private readonly completed = new GetRefundCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayGetRefundTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetRefundInput> {
    const operation = newGetRefundStep<GetRefundInput>({
      stepType: 'RazorpayGetRefund',
      inputCodec: exactIntegerJSONCodec<GetRefundInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "Read one refund." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the found result."
class GetRefundCompleted implements Step<QueryResult<RefundStatus>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<RefundStatus>>();
  getStepType(): string { return 'RazorpayGetRefundCompleted'; }
  execute(_context: Context, result: QueryResult<RefundStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an idempotent normal refund. */
export class CreateNormalRefundFlow implements Flow<CreateNormalRefundInput> {
  private readonly completed = new CreateNormalRefundCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayCreateNormalRefundTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateNormalRefundInput> {
    const operation = newCreateNormalRefundStep<CreateNormalRefundInput>({
      stepType: 'RazorpayCreateNormalRefund',
      inputCodec: exactIntegerJSONCodec<CreateNormalRefundInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "Create an idempotent normal refund." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the created result."
class CreateNormalRefundCompleted implements Step<MutationResult<RefundStatus>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<RefundStatus>>();
  getStepType(): string { return 'RazorpayCreateNormalRefundCompleted'; }
  execute(_context: Context, result: MutationResult<RefundStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List a page of payments. */
export class ListPaymentsFlow implements Flow<ListPaymentsInput> {
  private readonly completed = new ListPaymentsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayListPaymentsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListPaymentsInput> {
    const operation = newListPaymentsStep<ListPaymentsInput>({
      stepType: 'RazorpayListPayments',
      inputCodec: exactIntegerJSONCodec<ListPaymentsInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "List a page of payments." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the listed result."
class ListPaymentsCompleted implements Step<QueryResult<PaymentPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<PaymentPage>>();
  getStepType(): string { return 'RazorpayListPaymentsCompleted'; }
  execute(_context: Context, result: QueryResult<PaymentPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Capture a payment for its authorized amount. */
export class CapturePaymentFlow implements Flow<CapturePaymentInput> {
  private readonly completed = new CapturePaymentCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayCapturePaymentTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CapturePaymentInput> {
    const operation = newCapturePaymentStep<CapturePaymentInput>({
      stepType: 'RazorpayCapturePayment',
      inputCodec: exactIntegerJSONCodec<CapturePaymentInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "Capture a payment for its authorized amount." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      captured: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the captured result."
class CapturePaymentCompleted implements Step<MutationResult<PaymentStatus>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<PaymentStatus>>();
  getStepType(): string { return 'RazorpayCapturePaymentCompleted'; }
  execute(_context: Context, result: MutationResult<PaymentStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** List a page of orders. */
export class ListOrdersFlow implements Flow<ListOrdersInput> {
  private readonly completed = new ListOrdersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayListOrdersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListOrdersInput> {
    const operation = newListOrdersStep<ListOrdersInput>({
      stepType: 'RazorpayListOrders',
      inputCodec: exactIntegerJSONCodec<ListOrdersInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "List a page of orders." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the listed result."
class ListOrdersCompleted implements Step<QueryResult<OrderPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<OrderPage>>();
  getStepType(): string { return 'RazorpayListOrdersCompleted'; }
  execute(_context: Context, result: QueryResult<OrderPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one order. */
export class GetOrderFlow implements Flow<GetOrderInput> {
  private readonly completed = new GetOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayGetOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetOrderInput> {
    const operation = newGetOrderStep<GetOrderInput>({
      stepType: 'RazorpayGetOrder',
      inputCodec: exactIntegerJSONCodec<GetOrderInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "Read one order." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the found result."
class GetOrderCompleted implements Step<QueryResult<OrderSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<OrderSummary>>();
  getStepType(): string { return 'RazorpayGetOrderCompleted'; }
  execute(_context: Context, result: QueryResult<OrderSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create or recover an order by receipt. */
export class CreateOrderFlow implements Flow<CreateOrderInput> {
  private readonly completed = new CreateOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'RazorpayCreateOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateOrderInput> {
    const operation = newCreateOrderStep<CreateOrderInput>({
      stepType: 'RazorpayCreateOrder',
      inputCodec: exactIntegerJSONCodec<CreateOrderInput>(),
      annotations: { groupId: 'razorpay', groupLabel: 'Razorpay',
        explanation: "Create or recover an order by receipt." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:razorpay group-label:"Razorpay"
// dex:explanation text:"Return the created result."
class CreateOrderCompleted implements Step<MutationResult<OrderSummary>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<OrderSummary>>();
  getStepType(): string { return 'RazorpayCreateOrderCompleted'; }
  execute(_context: Context, result: MutationResult<OrderSummary>): StepDecision {
    return gracefulComplete(result.value);
  }
}
