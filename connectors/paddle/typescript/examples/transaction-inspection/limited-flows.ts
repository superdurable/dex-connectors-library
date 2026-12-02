// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CreateCustomerInput,
  type CreateDiscountInput,
  type CreatePriceInput,
  type CreateProductInput,
  type CreateTransactionInput,
  type PaddleCustomer,
  type PaddleDiscount,
  type PaddlePrice,
  type PaddleProduct,
  type TransactionStatus,
  newCreateCustomerStep,
  newCreateDiscountStep,
  newCreateProductStep,
  newCreatePriceStep,
  newCreateTransactionStep,
} from '@superdurable/connector-paddle';

const ConnectionName = 'paddle';


/** Create a Paddle customer. */
export class CreateCustomerFlow implements Flow<CreateCustomerInput> {
  private readonly completed = new CreateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleCreateCustomerTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<CreateCustomerInput> {
    const operation = newCreateCustomerStep<CreateCustomerInput>({
      stepType: 'PaddleCreateCustomer',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Create a Paddle customer." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class CreateCustomerCompleted implements Step<MutationResult<PaddleCustomer>> {
  getStepType(): string { return 'PaddleCreateCustomerCompleted'; }
  execute(context: Context, result: MutationResult<PaddleCustomer>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Paddle discount. */
export class CreateDiscountFlow implements Flow<CreateDiscountInput> {
  private readonly completed = new CreateDiscountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleCreateDiscountTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<CreateDiscountInput> {
    const operation = newCreateDiscountStep<CreateDiscountInput>({
      stepType: 'PaddleCreateDiscount',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Create a Paddle discount." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class CreateDiscountCompleted implements Step<MutationResult<PaddleDiscount>> {
  getStepType(): string { return 'PaddleCreateDiscountCompleted'; }
  execute(context: Context, result: MutationResult<PaddleDiscount>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Paddle product. */
export class CreateProductFlow implements Flow<CreateProductInput> {
  private readonly completed = new CreateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleCreateProductTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<CreateProductInput> {
    const operation = newCreateProductStep<CreateProductInput>({
      stepType: 'PaddleCreateProduct',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Create a Paddle product." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class CreateProductCompleted implements Step<MutationResult<PaddleProduct>> {
  getStepType(): string { return 'PaddleCreateProductCompleted'; }
  execute(context: Context, result: MutationResult<PaddleProduct>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Paddle price. */
export class CreatePriceFlow implements Flow<CreatePriceInput> {
  private readonly completed = new CreatePriceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleCreatePriceTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<CreatePriceInput> {
    const operation = newCreatePriceStep<CreatePriceInput>({
      stepType: 'PaddleCreatePrice',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Create a Paddle price." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class CreatePriceCompleted implements Step<MutationResult<PaddlePrice>> {
  getStepType(): string { return 'PaddleCreatePriceCompleted'; }
  execute(context: Context, result: MutationResult<PaddlePrice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a draft Paddle transaction. */
export class CreateTransactionFlow implements Flow<CreateTransactionInput> {
  private readonly completed = new CreateTransactionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleCreateTransactionTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<CreateTransactionInput> {
    const operation = newCreateTransactionStep<CreateTransactionInput>({
      stepType: 'PaddleCreateTransaction',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Create a draft Paddle transaction." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class CreateTransactionCompleted implements Step<MutationResult<TransactionStatus>> {
  getStepType(): string { return 'PaddleCreateTransactionCompleted'; }
  execute(context: Context, result: MutationResult<TransactionStatus>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
