// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CustomerProfile,
  type DisputeProfile,
  type DisputesPage,
  type GetCustomerInput,
  type GetDisputeInput,
  type GetPaymentMethodInput,
  type GetRefundInput,
  type PaymentMethodProfile,
  type RefundProfile,
  type SearchDisputesInput,
  type SearchTransactionsInput,
  type TransactionsPage,
  newGetDisputeStep,
  newSearchDisputesStep,
  newSearchTransactionsStep,
  newGetCustomerStep,
  newGetPaymentMethodStep,
  newGetRefundStep,
} from '@superdurable/connector-braintree';

const ConnectionName = 'braintree';


/** Read one dispute and its evidence. */
export class GetDisputeFlow implements Flow<GetDisputeInput> {
  private readonly completed = new GetDisputeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeGetDisputeTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<GetDisputeInput> {
    const operation = newGetDisputeStep<GetDisputeInput>({
      stepType: 'BraintreeGetDispute',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Read one dispute and its evidence." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class GetDisputeCompleted implements Step<QueryResult<DisputeProfile>> {
  getStepType(): string { return 'BraintreeGetDisputeCompleted'; }
  execute(context: Context, result: QueryResult<DisputeProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Search disputes by ID or status. */
export class SearchDisputesFlow implements Flow<SearchDisputesInput> {
  private readonly completed = new SearchDisputesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeSearchDisputesTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<SearchDisputesInput> {
    const operation = newSearchDisputesStep<SearchDisputesInput>({
      stepType: 'BraintreeSearchDisputes',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Search disputes by ID or status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      searched: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class SearchDisputesCompleted implements Step<QueryResult<DisputesPage>> {
  getStepType(): string { return 'BraintreeSearchDisputesCompleted'; }
  execute(context: Context, result: QueryResult<DisputesPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Search transactions by ID or order ID. */
export class SearchTransactionsFlow implements Flow<SearchTransactionsInput> {
  private readonly completed = new SearchTransactionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeSearchTransactionsTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<SearchTransactionsInput> {
    const operation = newSearchTransactionsStep<SearchTransactionsInput>({
      stepType: 'BraintreeSearchTransactions',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Search transactions by ID or order ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      searched: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class SearchTransactionsCompleted implements Step<QueryResult<TransactionsPage>> {
  getStepType(): string { return 'BraintreeSearchTransactionsCompleted'; }
  execute(context: Context, result: QueryResult<TransactionsPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read a Braintree customer ID, name, and email. */
export class GetCustomerFlow implements Flow<GetCustomerInput> {
  private readonly completed = new GetCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeGetCustomerTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<GetCustomerInput> {
    const operation = newGetCustomerStep<GetCustomerInput>({
      stepType: 'BraintreeGetCustomer',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Read a Braintree customer ID, name, and email." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class GetCustomerCompleted implements Step<QueryResult<CustomerProfile>> {
  getStepType(): string { return 'BraintreeGetCustomerCompleted'; }
  execute(context: Context, result: QueryResult<CustomerProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read a Braintree payment method ID and usage. */
export class GetPaymentMethodFlow implements Flow<GetPaymentMethodInput> {
  private readonly completed = new GetPaymentMethodCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeGetPaymentMethodTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<GetPaymentMethodInput> {
    const operation = newGetPaymentMethodStep<GetPaymentMethodInput>({
      stepType: 'BraintreeGetPaymentMethod',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Read a Braintree payment method ID and usage." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class GetPaymentMethodCompleted implements Step<QueryResult<PaymentMethodProfile>> {
  getStepType(): string { return 'BraintreeGetPaymentMethodCompleted'; }
  execute(context: Context, result: QueryResult<PaymentMethodProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read a Braintree refund ID and status. */
export class GetRefundFlow implements Flow<GetRefundInput> {
  private readonly completed = new GetRefundCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeGetRefundTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<GetRefundInput> {
    const operation = newGetRefundStep<GetRefundInput>({
      stepType: 'BraintreeGetRefund',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Read a Braintree refund ID and status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class GetRefundCompleted implements Step<QueryResult<RefundProfile>> {
  getStepType(): string { return 'BraintreeGetRefundCompleted'; }
  execute(context: Context, result: QueryResult<RefundProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
