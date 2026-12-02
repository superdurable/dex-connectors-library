// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CaptureTransactionInput,
  type ChargePaymentMethodInput,
  type CustomerDeleteResult,
  type CustomerProfile,
  type DeleteDisputeEvidenceInput,
  type DisputeEvidenceDeleteResult,
  type GetCustomerInput,
  type GetPaymentMethodInput,
  type GetTransactionInput,
  type PaymentMethodDeleteResult,
  type RefundProfile,
  type RefundTransactionInput,
  type TransactionProfile,
  type UpdateCustomerInput,
  newDeleteDisputeEvidenceStep,
  newChargePaymentMethodStep,
  newCaptureTransactionStep,
  newVoidTransactionStep,
  newRefundTransactionStep,
  newDeletePaymentMethodFromVaultStep,
  newUpdateCustomerStep,
  newDeleteCustomerStep,
} from '@superdurable/connector-braintree';

const ConnectionName = 'braintree';


/** Remove evidence from an open dispute. */
export class DeleteDisputeEvidenceFlow implements Flow<DeleteDisputeEvidenceInput> {
  private readonly completed = new DeleteDisputeEvidenceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeDeleteDisputeEvidenceTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<DeleteDisputeEvidenceInput> {
    const operation = newDeleteDisputeEvidenceStep<DeleteDisputeEvidenceInput>({
      stepType: 'BraintreeDeleteDisputeEvidence',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Remove evidence from an open dispute." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class DeleteDisputeEvidenceCompleted implements Step<MutationResult<DisputeEvidenceDeleteResult>> {
  getStepType(): string { return 'BraintreeDeleteDisputeEvidenceCompleted'; }
  execute(context: Context, result: MutationResult<DisputeEvidenceDeleteResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Charge a payment method with provider deduplication. */
export class ChargePaymentMethodFlow implements Flow<ChargePaymentMethodInput> {
  private readonly completed = new ChargePaymentMethodCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeChargePaymentMethodTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<ChargePaymentMethodInput> {
    const operation = newChargePaymentMethodStep<ChargePaymentMethodInput>({
      stepType: 'BraintreeChargePaymentMethod',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Charge a payment method with provider deduplication." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      charged: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class ChargePaymentMethodCompleted implements Step<MutationResult<TransactionProfile>> {
  getStepType(): string { return 'BraintreeChargePaymentMethodCompleted'; }
  execute(context: Context, result: MutationResult<TransactionProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Capture an authorized transaction. */
export class CaptureTransactionFlow implements Flow<CaptureTransactionInput> {
  private readonly completed = new CaptureTransactionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeCaptureTransactionTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<CaptureTransactionInput> {
    const operation = newCaptureTransactionStep<CaptureTransactionInput>({
      stepType: 'BraintreeCaptureTransaction',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Capture an authorized transaction." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      captured: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class CaptureTransactionCompleted implements Step<MutationResult<TransactionProfile>> {
  getStepType(): string { return 'BraintreeCaptureTransactionCompleted'; }
  execute(context: Context, result: MutationResult<TransactionProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Void an unsettled transaction. */
export class VoidTransactionFlow implements Flow<GetTransactionInput> {
  private readonly completed = new VoidTransactionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeVoidTransactionTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<GetTransactionInput> {
    const operation = newVoidTransactionStep<GetTransactionInput>({
      stepType: 'BraintreeVoidTransaction',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Void an unsettled transaction." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      voided: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class VoidTransactionCompleted implements Step<MutationResult<TransactionProfile>> {
  getStepType(): string { return 'BraintreeVoidTransactionCompleted'; }
  execute(context: Context, result: MutationResult<TransactionProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Refund a settled transaction. */
export class RefundTransactionFlow implements Flow<RefundTransactionInput> {
  private readonly completed = new RefundTransactionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeRefundTransactionTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<RefundTransactionInput> {
    const operation = newRefundTransactionStep<RefundTransactionInput>({
      stepType: 'BraintreeRefundTransaction',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Refund a settled transaction." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      refunded: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class RefundTransactionCompleted implements Step<MutationResult<RefundProfile>> {
  getStepType(): string { return 'BraintreeRefundTransactionCompleted'; }
  execute(context: Context, result: MutationResult<RefundProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a multi-use payment method from the vault. */
export class DeletePaymentMethodFromVaultFlow implements Flow<GetPaymentMethodInput> {
  private readonly completed = new DeletePaymentMethodFromVaultCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeDeletePaymentMethodFromVaultTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<GetPaymentMethodInput> {
    const operation = newDeletePaymentMethodFromVaultStep<GetPaymentMethodInput>({
      stepType: 'BraintreeDeletePaymentMethodFromVault',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Delete a multi-use payment method from the vault." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class DeletePaymentMethodFromVaultCompleted implements Step<MutationResult<PaymentMethodDeleteResult>> {
  getStepType(): string { return 'BraintreeDeletePaymentMethodFromVaultCompleted'; }
  execute(context: Context, result: MutationResult<PaymentMethodDeleteResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace a customer's selected contact details. */
export class UpdateCustomerFlow implements Flow<UpdateCustomerInput> {
  private readonly completed = new UpdateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeUpdateCustomerTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<UpdateCustomerInput> {
    const operation = newUpdateCustomerStep<UpdateCustomerInput>({
      stepType: 'BraintreeUpdateCustomer',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Replace a customer's selected contact details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class UpdateCustomerCompleted implements Step<MutationResult<CustomerProfile>> {
  getStepType(): string { return 'BraintreeUpdateCustomerCompleted'; }
  execute(context: Context, result: MutationResult<CustomerProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a customer without vaulted payment methods. */
export class DeleteCustomerFlow implements Flow<GetCustomerInput> {
  private readonly completed = new DeleteCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeDeleteCustomerTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<GetCustomerInput> {
    const operation = newDeleteCustomerStep<GetCustomerInput>({
      stepType: 'BraintreeDeleteCustomer',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Delete a customer without vaulted payment methods." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class DeleteCustomerCompleted implements Step<MutationResult<CustomerDeleteResult>> {
  getStepType(): string { return 'BraintreeDeleteCustomerCompleted'; }
  execute(context: Context, result: MutationResult<CustomerDeleteResult>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
