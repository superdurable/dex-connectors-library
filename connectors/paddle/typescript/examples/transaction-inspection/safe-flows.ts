// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CustomerIDInput,
  type DiscountIDInput,
  type GetTransactionInput,
  type PaddleCustomer,
  type PaddleDiscount,
  type PaddlePrice,
  type PaddleProduct,
  type PaddleSubscription,
  type PriceIDInput,
  type ProductIDInput,
  type SetNextBillingDateInput,
  type TransactionStatus,
  type UpdateCustomerInput,
  type UpdateDiscountInput,
  type UpdatePriceInput,
  type UpdateProductInput,
  type UpdateTransactionInput,
  newUpdateCustomerStep,
  newArchiveCustomerStep,
  newUpdateDiscountStep,
  newArchiveDiscountStep,
  newUpdateProductStep,
  newArchiveProductStep,
  newUpdatePriceStep,
  newArchivePriceStep,
  newUpdateTransactionStep,
  newCancelTransactionStep,
  newSetNextBillingDateStep,
} from '@superdurable/connector-paddle';

const ConnectionName = 'paddle';


/** Update a Paddle customer. */
export class UpdateCustomerFlow implements Flow<UpdateCustomerInput> {
  private readonly completed = new UpdateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleUpdateCustomerTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<UpdateCustomerInput> {
    const operation = newUpdateCustomerStep<UpdateCustomerInput>({
      stepType: 'PaddleUpdateCustomer',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Update a Paddle customer." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class UpdateCustomerCompleted implements Step<MutationResult<PaddleCustomer>> {
  getStepType(): string { return 'PaddleUpdateCustomerCompleted'; }
  execute(context: Context, result: MutationResult<PaddleCustomer>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Archive a Paddle customer. */
export class ArchiveCustomerFlow implements Flow<CustomerIDInput> {
  private readonly completed = new ArchiveCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleArchiveCustomerTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<CustomerIDInput> {
    const operation = newArchiveCustomerStep<CustomerIDInput>({
      stepType: 'PaddleArchiveCustomer',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Archive a Paddle customer." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      archived: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ArchiveCustomerCompleted implements Step<MutationResult<PaddleCustomer>> {
  getStepType(): string { return 'PaddleArchiveCustomerCompleted'; }
  execute(context: Context, result: MutationResult<PaddleCustomer>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Paddle discount. */
export class UpdateDiscountFlow implements Flow<UpdateDiscountInput> {
  private readonly completed = new UpdateDiscountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleUpdateDiscountTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<UpdateDiscountInput> {
    const operation = newUpdateDiscountStep<UpdateDiscountInput>({
      stepType: 'PaddleUpdateDiscount',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Update a Paddle discount." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class UpdateDiscountCompleted implements Step<MutationResult<PaddleDiscount>> {
  getStepType(): string { return 'PaddleUpdateDiscountCompleted'; }
  execute(context: Context, result: MutationResult<PaddleDiscount>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Archive a Paddle discount. */
export class ArchiveDiscountFlow implements Flow<DiscountIDInput> {
  private readonly completed = new ArchiveDiscountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleArchiveDiscountTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<DiscountIDInput> {
    const operation = newArchiveDiscountStep<DiscountIDInput>({
      stepType: 'PaddleArchiveDiscount',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Archive a Paddle discount." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      archived: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ArchiveDiscountCompleted implements Step<MutationResult<PaddleDiscount>> {
  getStepType(): string { return 'PaddleArchiveDiscountCompleted'; }
  execute(context: Context, result: MutationResult<PaddleDiscount>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Paddle product. */
export class UpdateProductFlow implements Flow<UpdateProductInput> {
  private readonly completed = new UpdateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleUpdateProductTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<UpdateProductInput> {
    const operation = newUpdateProductStep<UpdateProductInput>({
      stepType: 'PaddleUpdateProduct',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Update a Paddle product." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class UpdateProductCompleted implements Step<MutationResult<PaddleProduct>> {
  getStepType(): string { return 'PaddleUpdateProductCompleted'; }
  execute(context: Context, result: MutationResult<PaddleProduct>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Archive a Paddle product. */
export class ArchiveProductFlow implements Flow<ProductIDInput> {
  private readonly completed = new ArchiveProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleArchiveProductTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<ProductIDInput> {
    const operation = newArchiveProductStep<ProductIDInput>({
      stepType: 'PaddleArchiveProduct',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Archive a Paddle product." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      archived: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ArchiveProductCompleted implements Step<MutationResult<PaddleProduct>> {
  getStepType(): string { return 'PaddleArchiveProductCompleted'; }
  execute(context: Context, result: MutationResult<PaddleProduct>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Paddle price. */
export class UpdatePriceFlow implements Flow<UpdatePriceInput> {
  private readonly completed = new UpdatePriceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleUpdatePriceTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<UpdatePriceInput> {
    const operation = newUpdatePriceStep<UpdatePriceInput>({
      stepType: 'PaddleUpdatePrice',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Update a Paddle price." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class UpdatePriceCompleted implements Step<MutationResult<PaddlePrice>> {
  getStepType(): string { return 'PaddleUpdatePriceCompleted'; }
  execute(context: Context, result: MutationResult<PaddlePrice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Archive a Paddle price. */
export class ArchivePriceFlow implements Flow<PriceIDInput> {
  private readonly completed = new ArchivePriceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleArchivePriceTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<PriceIDInput> {
    const operation = newArchivePriceStep<PriceIDInput>({
      stepType: 'PaddleArchivePrice',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Archive a Paddle price." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      archived: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ArchivePriceCompleted implements Step<MutationResult<PaddlePrice>> {
  getStepType(): string { return 'PaddleArchivePriceCompleted'; }
  execute(context: Context, result: MutationResult<PaddlePrice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Paddle transaction. */
export class UpdateTransactionFlow implements Flow<UpdateTransactionInput> {
  private readonly completed = new UpdateTransactionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleUpdateTransactionTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<UpdateTransactionInput> {
    const operation = newUpdateTransactionStep<UpdateTransactionInput>({
      stepType: 'PaddleUpdateTransaction',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Update a Paddle transaction." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class UpdateTransactionCompleted implements Step<MutationResult<TransactionStatus>> {
  getStepType(): string { return 'PaddleUpdateTransactionCompleted'; }
  execute(context: Context, result: MutationResult<TransactionStatus>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Cancel a Paddle transaction. */
export class CancelTransactionFlow implements Flow<GetTransactionInput> {
  private readonly completed = new CancelTransactionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleCancelTransactionTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<GetTransactionInput> {
    const operation = newCancelTransactionStep<GetTransactionInput>({
      stepType: 'PaddleCancelTransaction',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Cancel a Paddle transaction." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      canceled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class CancelTransactionCompleted implements Step<MutationResult<TransactionStatus>> {
  getStepType(): string { return 'PaddleCancelTransactionCompleted'; }
  execute(context: Context, result: MutationResult<TransactionStatus>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Change the next Paddle renewal without immediate billing. */
export class SetNextBillingDateFlow implements Flow<SetNextBillingDateInput> {
  private readonly completed = new SetNextBillingDateCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleSetNextBillingDateTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<SetNextBillingDateInput> {
    const operation = newSetNextBillingDateStep<SetNextBillingDateInput>({
      stepType: 'PaddleSetNextBillingDate',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Change the next Paddle renewal without immediate billing." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class SetNextBillingDateCompleted implements Step<MutationResult<PaddleSubscription>> {
  getStepType(): string { return 'PaddleSetNextBillingDateCompleted'; }
  execute(context: Context, result: MutationResult<PaddleSubscription>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
