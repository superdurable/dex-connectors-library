// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CreateCustomerInput,
  type CreateDisputeFileEvidenceInput,
  type CreateDisputeTextEvidenceInput,
  type CustomerProfile,
  type DisputeEvidenceProfile,
  type DisputeProfile,
  type DisputeTextEvidenceProfile,
  type GetDisputeInput,
  type PaymentMethodProfile,
  type UpdateCreditCardBillingAddressInput,
  type UpdateCreditCardCardholderNameInput,
  type UpdateCreditCardExpirationDateInput,
  type VaultPaymentMethodInput,
  newAcceptDisputeStep,
  newCreateDisputeTextEvidenceStep,
  newCreateDisputeFileEvidenceStep,
  newFinalizeDisputeStep,
  newVaultPaymentMethodStep,
  newUpdateCreditCardCardholderNameStep,
  newUpdateCreditCardExpirationDateStep,
  newUpdateCreditCardBillingAddressStep,
  newCreateCustomerStep,
} from '@superdurable/connector-braintree';

const ConnectionName = 'braintree';


/** Accept the liability for an open dispute. */
export class AcceptDisputeFlow implements Flow<GetDisputeInput> {
  private readonly completed = new AcceptDisputeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeAcceptDisputeTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<GetDisputeInput> {
    const operation = newAcceptDisputeStep<GetDisputeInput>({
      stepType: 'BraintreeAcceptDispute',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Accept the liability for an open dispute." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      accepted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class AcceptDisputeCompleted implements Step<MutationResult<DisputeProfile>> {
  getStepType(): string { return 'BraintreeAcceptDisputeCompleted'; }
  execute(context: Context, result: MutationResult<DisputeProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Attach categorized text to an open dispute. */
export class CreateDisputeTextEvidenceFlow implements Flow<CreateDisputeTextEvidenceInput> {
  private readonly completed = new CreateDisputeTextEvidenceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeCreateDisputeTextEvidenceTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<CreateDisputeTextEvidenceInput> {
    const operation = newCreateDisputeTextEvidenceStep<CreateDisputeTextEvidenceInput>({
      stepType: 'BraintreeCreateDisputeTextEvidence',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Attach categorized text to an open dispute." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class CreateDisputeTextEvidenceCompleted implements Step<MutationResult<DisputeTextEvidenceProfile>> {
  getStepType(): string { return 'BraintreeCreateDisputeTextEvidenceCompleted'; }
  execute(context: Context, result: MutationResult<DisputeTextEvidenceProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Upload a verified evidence file to an open dispute. */
export class CreateDisputeFileEvidenceFlow implements Flow<CreateDisputeFileEvidenceInput> {
  private readonly completed = new CreateDisputeFileEvidenceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeCreateDisputeFileEvidenceTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<CreateDisputeFileEvidenceInput> {
    const operation = newCreateDisputeFileEvidenceStep<CreateDisputeFileEvidenceInput>({
      stepType: 'BraintreeCreateDisputeFileEvidence',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Upload a verified evidence file to an open dispute." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class CreateDisputeFileEvidenceCompleted implements Step<MutationResult<DisputeEvidenceProfile>> {
  getStepType(): string { return 'BraintreeCreateDisputeFileEvidenceCompleted'; }
  execute(context: Context, result: MutationResult<DisputeEvidenceProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Submit the collected evidence for an open dispute. */
export class FinalizeDisputeFlow implements Flow<GetDisputeInput> {
  private readonly completed = new FinalizeDisputeCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeFinalizeDisputeTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<GetDisputeInput> {
    const operation = newFinalizeDisputeStep<GetDisputeInput>({
      stepType: 'BraintreeFinalizeDispute',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Submit the collected evidence for an open dispute." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      finalized: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class FinalizeDisputeCompleted implements Step<MutationResult<DisputeProfile>> {
  getStepType(): string { return 'BraintreeFinalizeDisputeCompleted'; }
  execute(context: Context, result: MutationResult<DisputeProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Save a single-use payment method in the vault. */
export class VaultPaymentMethodFlow implements Flow<VaultPaymentMethodInput> {
  private readonly completed = new VaultPaymentMethodCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeVaultPaymentMethodTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<VaultPaymentMethodInput> {
    const operation = newVaultPaymentMethodStep<VaultPaymentMethodInput>({
      stepType: 'BraintreeVaultPaymentMethod',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Save a single-use payment method in the vault." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      vaulted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class VaultPaymentMethodCompleted implements Step<MutationResult<PaymentMethodProfile>> {
  getStepType(): string { return 'BraintreeVaultPaymentMethodCompleted'; }
  execute(context: Context, result: MutationResult<PaymentMethodProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace the vaulted cardholder's name. */
export class UpdateCreditCardCardholderNameFlow implements Flow<UpdateCreditCardCardholderNameInput> {
  private readonly completed = new UpdateCreditCardCardholderNameCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeUpdateCreditCardCardholderNameTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<UpdateCreditCardCardholderNameInput> {
    const operation = newUpdateCreditCardCardholderNameStep<UpdateCreditCardCardholderNameInput>({
      stepType: 'BraintreeUpdateCreditCardCardholderName',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Replace the vaulted cardholder's name." },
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
class UpdateCreditCardCardholderNameCompleted implements Step<MutationResult<PaymentMethodProfile>> {
  getStepType(): string { return 'BraintreeUpdateCreditCardCardholderNameCompleted'; }
  execute(context: Context, result: MutationResult<PaymentMethodProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace the expiration date of a vaulted card. */
export class UpdateCreditCardExpirationDateFlow implements Flow<UpdateCreditCardExpirationDateInput> {
  private readonly completed = new UpdateCreditCardExpirationDateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeUpdateCreditCardExpirationDateTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<UpdateCreditCardExpirationDateInput> {
    const operation = newUpdateCreditCardExpirationDateStep<UpdateCreditCardExpirationDateInput>({
      stepType: 'BraintreeUpdateCreditCardExpirationDate',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Replace the expiration date of a vaulted card." },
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
class UpdateCreditCardExpirationDateCompleted implements Step<MutationResult<PaymentMethodProfile>> {
  getStepType(): string { return 'BraintreeUpdateCreditCardExpirationDateCompleted'; }
  execute(context: Context, result: MutationResult<PaymentMethodProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Replace the billing address of a vaulted card. */
export class UpdateCreditCardBillingAddressFlow implements Flow<UpdateCreditCardBillingAddressInput> {
  private readonly completed = new UpdateCreditCardBillingAddressCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeUpdateCreditCardBillingAddressTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<UpdateCreditCardBillingAddressInput> {
    const operation = newUpdateCreditCardBillingAddressStep<UpdateCreditCardBillingAddressInput>({
      stepType: 'BraintreeUpdateCreditCardBillingAddress',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Replace the billing address of a vaulted card." },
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
class UpdateCreditCardBillingAddressCompleted implements Step<MutationResult<PaymentMethodProfile>> {
  getStepType(): string { return 'BraintreeUpdateCreditCardBillingAddressCompleted'; }
  execute(context: Context, result: MutationResult<PaymentMethodProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a customer profile. */
export class CreateCustomerFlow implements Flow<CreateCustomerInput> {
  private readonly completed = new CreateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'BraintreeCreateCustomerTypeScript'; }
  /** Register the Braintree operation and completion Steps. */
  getSteps(): StepList<CreateCustomerInput> {
    const operation = newCreateCustomerStep<CreateCustomerInput>({
      stepType: 'BraintreeCreateCustomer',
      annotations: { groupId: 'braintree', groupLabel: 'Braintree', explanation: "Create a customer profile." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:braintree group-label:"Braintree"
// dex:explanation text:"Return the successful result."
class CreateCustomerCompleted implements Step<MutationResult<CustomerProfile>> {
  getStepType(): string { return 'BraintreeCreateCustomerCompleted'; }
  execute(context: Context, result: MutationResult<CustomerProfile>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
