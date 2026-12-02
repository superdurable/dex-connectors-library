// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newApproveInvoiceStep,
  newArchiveProductStep,
  newCreateCustomerStep,
  newCreateInvoiceStep,
  newCreateProductStep,
  newDeleteCustomerStep,
  newDeleteInvoiceStep,
  newGetInvoiceStep,
  newGetProductStep,
  newListCustomersStep,
  newListInvoicesStep,
  newListProductsStep,
  newSendInvoiceStep,
  newUpdateCustomerStep,
  newUpdateInvoiceStep,
  newUpdateProductStep,
  type ApproveInvoiceInput,
  type ArchiveProductInput,
  type Connection,
  type CreateCustomerInput,
  type CreateInvoiceInput,
  type CreateProductInput,
  type CustomerPage,
  type CustomerProfile,
  type DeleteCustomerInput,
  type DeleteInvoiceInput,
  type DeletedCustomer,
  type DeletedInvoice,
  type GetInvoiceInput,
  type GetProductInput,
  type InvoicePage,
  type InvoiceProfile,
  type ListCustomersInput,
  type ListInvoicesInput,
  type ListProductsInput,
  type ProductPage,
  type ProductProfile,
  type SendInvoiceInput,
  type SentInvoice,
  type UpdateCustomerInput,
  type UpdateInvoiceInput,
  type UpdateProductInput,
} from '@superdurable/connector-wave';

const ConnectionName = 'wave';


/** Replace the editorial fields of a Wave post. */
export class ListCustomersFlow implements Flow<ListCustomersInput> {
  private readonly completed = new ListCustomersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveListCustomersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCustomersInput> {
    const operation = newListCustomersStep<ListCustomersInput>({
      stepType: 'WaveListCustomers',
      inputCodec: exactIntegerJSONCodec<ListCustomersInput>(),
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the listed result."
class ListCustomersCompleted implements Step<QueryResult<CustomerPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CustomerPage>>();
  getStepType(): string { return 'WaveListCustomersCompleted'; }
  execute(_context: Context, result: QueryResult<CustomerPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class CreateCustomerFlow implements Flow<CreateCustomerInput> {
  private readonly completed = new CreateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveCreateCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCustomerInput> {
    const operation = newCreateCustomerStep<CreateCustomerInput>({
      stepType: 'WaveCreateCustomer',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the created result."
class CreateCustomerCompleted implements Step<MutationResult<CustomerProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CustomerProfile>>();
  getStepType(): string { return 'WaveCreateCustomerCompleted'; }
  execute(_context: Context, result: MutationResult<CustomerProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class UpdateCustomerFlow implements Flow<UpdateCustomerInput> {
  private readonly completed = new UpdateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveUpdateCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCustomerInput> {
    const operation = newUpdateCustomerStep<UpdateCustomerInput>({
      stepType: 'WaveUpdateCustomer',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the updated result."
class UpdateCustomerCompleted implements Step<MutationResult<CustomerProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<CustomerProfile>>();
  getStepType(): string { return 'WaveUpdateCustomerCompleted'; }
  execute(_context: Context, result: MutationResult<CustomerProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class DeleteCustomerFlow implements Flow<DeleteCustomerInput> {
  private readonly completed = new DeleteCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveDeleteCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteCustomerInput> {
    const operation = newDeleteCustomerStep<DeleteCustomerInput>({
      stepType: 'WaveDeleteCustomer',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the deleted result."
class DeleteCustomerCompleted implements Step<MutationResult<DeletedCustomer>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedCustomer>>();
  getStepType(): string { return 'WaveDeleteCustomerCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedCustomer>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class ListProductsFlow implements Flow<ListProductsInput> {
  private readonly completed = new ListProductsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveListProductsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListProductsInput> {
    const operation = newListProductsStep<ListProductsInput>({
      stepType: 'WaveListProducts',
      inputCodec: exactIntegerJSONCodec<ListProductsInput>(),
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the listed result."
class ListProductsCompleted implements Step<QueryResult<ProductPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ProductPage>>();
  getStepType(): string { return 'WaveListProductsCompleted'; }
  execute(_context: Context, result: QueryResult<ProductPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class GetProductFlow implements Flow<GetProductInput> {
  private readonly completed = new GetProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveGetProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetProductInput> {
    const operation = newGetProductStep<GetProductInput>({
      stepType: 'WaveGetProduct',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the found result."
class GetProductCompleted implements Step<QueryResult<ProductProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ProductProfile>>();
  getStepType(): string { return 'WaveGetProductCompleted'; }
  execute(_context: Context, result: QueryResult<ProductProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class CreateProductFlow implements Flow<CreateProductInput> {
  private readonly completed = new CreateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveCreateProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateProductInput> {
    const operation = newCreateProductStep<CreateProductInput>({
      stepType: 'WaveCreateProduct',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the created result."
class CreateProductCompleted implements Step<MutationResult<ProductProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ProductProfile>>();
  getStepType(): string { return 'WaveCreateProductCompleted'; }
  execute(_context: Context, result: MutationResult<ProductProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class UpdateProductFlow implements Flow<UpdateProductInput> {
  private readonly completed = new UpdateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveUpdateProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateProductInput> {
    const operation = newUpdateProductStep<UpdateProductInput>({
      stepType: 'WaveUpdateProduct',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the updated result."
class UpdateProductCompleted implements Step<MutationResult<ProductProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ProductProfile>>();
  getStepType(): string { return 'WaveUpdateProductCompleted'; }
  execute(_context: Context, result: MutationResult<ProductProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class ArchiveProductFlow implements Flow<ArchiveProductInput> {
  private readonly completed = new ArchiveProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveArchiveProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ArchiveProductInput> {
    const operation = newArchiveProductStep<ArchiveProductInput>({
      stepType: 'WaveArchiveProduct',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      archived: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the archived result."
class ArchiveProductCompleted implements Step<MutationResult<ProductProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<ProductProfile>>();
  getStepType(): string { return 'WaveArchiveProductCompleted'; }
  execute(_context: Context, result: MutationResult<ProductProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class ListInvoicesFlow implements Flow<ListInvoicesInput> {
  private readonly completed = new ListInvoicesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveListInvoicesTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListInvoicesInput> {
    const operation = newListInvoicesStep<ListInvoicesInput>({
      stepType: 'WaveListInvoices',
      inputCodec: exactIntegerJSONCodec<ListInvoicesInput>(),
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the listed result."
class ListInvoicesCompleted implements Step<QueryResult<InvoicePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InvoicePage>>();
  getStepType(): string { return 'WaveListInvoicesCompleted'; }
  execute(_context: Context, result: QueryResult<InvoicePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class GetInvoiceFlow implements Flow<GetInvoiceInput> {
  private readonly completed = new GetInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveGetInvoiceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetInvoiceInput> {
    const operation = newGetInvoiceStep<GetInvoiceInput>({
      stepType: 'WaveGetInvoice',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the found result."
class GetInvoiceCompleted implements Step<QueryResult<InvoiceProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InvoiceProfile>>();
  getStepType(): string { return 'WaveGetInvoiceCompleted'; }
  execute(_context: Context, result: QueryResult<InvoiceProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class CreateInvoiceFlow implements Flow<CreateInvoiceInput> {
  private readonly completed = new CreateInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveCreateInvoiceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateInvoiceInput> {
    const operation = newCreateInvoiceStep<CreateInvoiceInput>({
      stepType: 'WaveCreateInvoice',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the created result."
class CreateInvoiceCompleted implements Step<MutationResult<InvoiceProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InvoiceProfile>>();
  getStepType(): string { return 'WaveCreateInvoiceCompleted'; }
  execute(_context: Context, result: MutationResult<InvoiceProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class UpdateInvoiceFlow implements Flow<UpdateInvoiceInput> {
  private readonly completed = new UpdateInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveUpdateInvoiceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateInvoiceInput> {
    const operation = newUpdateInvoiceStep<UpdateInvoiceInput>({
      stepType: 'WaveUpdateInvoice',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the updated result."
class UpdateInvoiceCompleted implements Step<MutationResult<InvoiceProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InvoiceProfile>>();
  getStepType(): string { return 'WaveUpdateInvoiceCompleted'; }
  execute(_context: Context, result: MutationResult<InvoiceProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class ApproveInvoiceFlow implements Flow<ApproveInvoiceInput> {
  private readonly completed = new ApproveInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveApproveInvoiceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ApproveInvoiceInput> {
    const operation = newApproveInvoiceStep<ApproveInvoiceInput>({
      stepType: 'WaveApproveInvoice',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      approved: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the approved result."
class ApproveInvoiceCompleted implements Step<MutationResult<InvoiceProfile>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InvoiceProfile>>();
  getStepType(): string { return 'WaveApproveInvoiceCompleted'; }
  execute(_context: Context, result: MutationResult<InvoiceProfile>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class DeleteInvoiceFlow implements Flow<DeleteInvoiceInput> {
  private readonly completed = new DeleteInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveDeleteInvoiceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteInvoiceInput> {
    const operation = newDeleteInvoiceStep<DeleteInvoiceInput>({
      stepType: 'WaveDeleteInvoice',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the deleted result."
class DeleteInvoiceCompleted implements Step<MutationResult<DeletedInvoice>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedInvoice>>();
  getStepType(): string { return 'WaveDeleteInvoiceCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedInvoice>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace the editorial fields of a Wave post. */
export class SendInvoiceFlow implements Flow<SendInvoiceInput> {
  private readonly completed = new SendInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WaveSendInvoiceTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<SendInvoiceInput> {
    const operation = newSendInvoiceStep<SendInvoiceInput>({
      stepType: 'WaveSendInvoice',
      annotations: { groupId: 'wave', groupLabel: 'Wave',
        explanation: 'Replace the editorial fields of a Wave post.' },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      sent: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:wave group-label:"Wave"
// dex:explanation text:"Return the sent result."
class SendInvoiceCompleted implements Step<MutationResult<SentInvoice>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SentInvoice>>();
  getStepType(): string { return 'WaveSendInvoiceCompleted'; }
  execute(_context: Context, result: MutationResult<SentInvoice>): StepDecision {
    return gracefulComplete(result.value);
  }
}
