// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CancelInvoiceInput,
  type CatalogObject,
  type CreateCustomerInput,
  type CreateInvoiceInput,
  type CreateOrderInput,
  type Customer,
  type DeleteCatalogObjectInput,
  type DeleteCustomerInput,
  type DeleteInvoiceInput,
  type DeletedCatalogObjects,
  type DeletedCustomer,
  type DeletedInvoice,
  type InventoryCounts,
  type Invoice,
  type Order,
  type PublishInvoiceInput,
  type SetInventoryPhysicalCountInput,
  type UpdateCustomerInput,
  type UpdateInvoiceInput,
  type UpdateOrderInput,
  type UpsertCatalogObjectInput,
  newCreateCustomerStep,
  newUpdateCustomerStep,
  newDeleteCustomerStep,
  newCreateOrderStep,
  newUpdateOrderStep,
  newUpsertCatalogObjectStep,
  newDeleteCatalogObjectStep,
  newCreateInvoiceStep,
  newUpdateInvoiceStep,
  newPublishInvoiceStep,
  newCancelInvoiceStep,
  newDeleteInvoiceStep,
  newSetInventoryPhysicalCountStep,
} from '@superdurable/connector-square';

const ConnectionName = 'square';


/** Create a Square customer with a stable idempotency key. */
export class CreateCustomerFlow implements Flow<CreateCustomerInput> {
  private readonly completed = new CreateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareCreateCustomerTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<CreateCustomerInput> {
    const operation = newCreateCustomerStep<CreateCustomerInput>({
      stepType: 'SquareCreateCustomer',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Create a Square customer with a stable idempotency key." },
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
class CreateCustomerCompleted implements Step<MutationResult<Customer>> {
  getStepType(): string { return 'SquareCreateCustomerCompleted'; }
  execute(context: Context, result: MutationResult<Customer>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update a Square customer profile with absolute field values. */
export class UpdateCustomerFlow implements Flow<UpdateCustomerInput> {
  private readonly completed = new UpdateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareUpdateCustomerTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<UpdateCustomerInput> {
    const operation = newUpdateCustomerStep<UpdateCustomerInput>({
      stepType: 'SquareUpdateCustomer',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Update a Square customer profile with absolute field values." },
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
class UpdateCustomerCompleted implements Step<MutationResult<Customer>> {
  getStepType(): string { return 'SquareUpdateCustomerCompleted'; }
  execute(context: Context, result: MutationResult<Customer>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a Square customer profile. */
export class DeleteCustomerFlow implements Flow<DeleteCustomerInput> {
  private readonly completed = new DeleteCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareDeleteCustomerTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<DeleteCustomerInput> {
    const operation = newDeleteCustomerStep<DeleteCustomerInput>({
      stepType: 'SquareDeleteCustomer',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Delete a Square customer profile." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class DeleteCustomerCompleted implements Step<MutationResult<DeletedCustomer>> {
  getStepType(): string { return 'SquareDeleteCustomerCompleted'; }
  execute(context: Context, result: MutationResult<DeletedCustomer>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a Square order with a stable idempotency key. */
export class CreateOrderFlow implements Flow<CreateOrderInput> {
  private readonly completed = new CreateOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareCreateOrderTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<CreateOrderInput> {
    const operation = newCreateOrderStep<CreateOrderInput>({
      stepType: 'SquareCreateOrder',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Create a Square order with a stable idempotency key." },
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
class CreateOrderCompleted implements Step<MutationResult<Order>> {
  getStepType(): string { return 'SquareCreateOrderCompleted'; }
  execute(context: Context, result: MutationResult<Order>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update an open Square order. */
export class UpdateOrderFlow implements Flow<UpdateOrderInput> {
  private readonly completed = new UpdateOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareUpdateOrderTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<UpdateOrderInput> {
    const operation = newUpdateOrderStep<UpdateOrderInput>({
      stepType: 'SquareUpdateOrder',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Update an open Square order." },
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
class UpdateOrderCompleted implements Step<MutationResult<Order>> {
  getStepType(): string { return 'SquareUpdateOrderCompleted'; }
  execute(context: Context, result: MutationResult<Order>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create or fully replace one Square catalog item. */
export class UpsertCatalogObjectFlow implements Flow<UpsertCatalogObjectInput> {
  private readonly completed = new UpsertCatalogObjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareUpsertCatalogObjectTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<UpsertCatalogObjectInput> {
    const operation = newUpsertCatalogObjectStep<UpsertCatalogObjectInput>({
      stepType: 'SquareUpsertCatalogObject',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Create or fully replace one Square catalog item." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      upserted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class UpsertCatalogObjectCompleted implements Step<MutationResult<CatalogObject>> {
  getStepType(): string { return 'SquareUpsertCatalogObjectCompleted'; }
  execute(context: Context, result: MutationResult<CatalogObject>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete one Square catalog item and its dependent variations. */
export class DeleteCatalogObjectFlow implements Flow<DeleteCatalogObjectInput> {
  private readonly completed = new DeleteCatalogObjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareDeleteCatalogObjectTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<DeleteCatalogObjectInput> {
    const operation = newDeleteCatalogObjectStep<DeleteCatalogObjectInput>({
      stepType: 'SquareDeleteCatalogObject',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Delete one Square catalog item and its dependent variations." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class DeleteCatalogObjectCompleted implements Step<MutationResult<DeletedCatalogObjects>> {
  getStepType(): string { return 'SquareDeleteCatalogObjectCompleted'; }
  execute(context: Context, result: MutationResult<DeletedCatalogObjects>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Create a draft email invoice for an open order. */
export class CreateInvoiceFlow implements Flow<CreateInvoiceInput> {
  private readonly completed = new CreateInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareCreateInvoiceTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<CreateInvoiceInput> {
    const operation = newCreateInvoiceStep<CreateInvoiceInput>({
      stepType: 'SquareCreateInvoice',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Create a draft email invoice for an open order." },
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
class CreateInvoiceCompleted implements Step<MutationResult<Invoice>> {
  getStepType(): string { return 'SquareCreateInvoiceCompleted'; }
  execute(context: Context, result: MutationResult<Invoice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Update the description of a Square invoice by version. */
export class UpdateInvoiceFlow implements Flow<UpdateInvoiceInput> {
  private readonly completed = new UpdateInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareUpdateInvoiceTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<UpdateInvoiceInput> {
    const operation = newUpdateInvoiceStep<UpdateInvoiceInput>({
      stepType: 'SquareUpdateInvoice',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Update the description of a Square invoice by version." },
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
class UpdateInvoiceCompleted implements Step<MutationResult<Invoice>> {
  getStepType(): string { return 'SquareUpdateInvoiceCompleted'; }
  execute(context: Context, result: MutationResult<Invoice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Publish a draft Square invoice using a stable idempotency key. */
export class PublishInvoiceFlow implements Flow<PublishInvoiceInput> {
  private readonly completed = new PublishInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquarePublishInvoiceTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<PublishInvoiceInput> {
    const operation = newPublishInvoiceStep<PublishInvoiceInput>({
      stepType: 'SquarePublishInvoice',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Publish a draft Square invoice using a stable idempotency key." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      published: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class PublishInvoiceCompleted implements Step<MutationResult<Invoice>> {
  getStepType(): string { return 'SquarePublishInvoiceCompleted'; }
  execute(context: Context, result: MutationResult<Invoice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Cancel a published Square invoice. */
export class CancelInvoiceFlow implements Flow<CancelInvoiceInput> {
  private readonly completed = new CancelInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareCancelInvoiceTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<CancelInvoiceInput> {
    const operation = newCancelInvoiceStep<CancelInvoiceInput>({
      stepType: 'SquareCancelInvoice',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Cancel a published Square invoice." },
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
class CancelInvoiceCompleted implements Step<MutationResult<Invoice>> {
  getStepType(): string { return 'SquareCancelInvoiceCompleted'; }
  execute(context: Context, result: MutationResult<Invoice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Delete a draft Square invoice. */
export class DeleteInvoiceFlow implements Flow<DeleteInvoiceInput> {
  private readonly completed = new DeleteInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareDeleteInvoiceTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<DeleteInvoiceInput> {
    const operation = newDeleteInvoiceStep<DeleteInvoiceInput>({
      stepType: 'SquareDeleteInvoice',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Delete a draft Square invoice." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class DeleteInvoiceCompleted implements Step<MutationResult<DeletedInvoice>> {
  getStepType(): string { return 'SquareDeleteInvoiceCompleted'; }
  execute(context: Context, result: MutationResult<DeletedInvoice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Reconcile one variation's physical count with a UUID idempotency key. */
export class SetInventoryPhysicalCountFlow implements Flow<SetInventoryPhysicalCountInput> {
  private readonly completed = new SetInventoryPhysicalCountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareSetInventoryPhysicalCountTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<SetInventoryPhysicalCountInput> {
    const operation = newSetInventoryPhysicalCountStep<SetInventoryPhysicalCountInput>({
      stepType: 'SquareSetInventoryPhysicalCount',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Reconcile one variation's physical count with a UUID idempotency key." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      reconciled: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class SetInventoryPhysicalCountCompleted implements Step<MutationResult<InventoryCounts>> {
  getStepType(): string { return 'SquareSetInventoryPhysicalCountCompleted'; }
  execute(context: Context, result: MutationResult<InventoryCounts>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
