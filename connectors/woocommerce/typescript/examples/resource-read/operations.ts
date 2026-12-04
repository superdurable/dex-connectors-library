// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCreateCustomerStep,
  newCreateOrderStep,
  newCreateProductStep,
  newDeleteCustomerStep,
  newDeleteOrderStep,
  newDeleteProductStep,
  newGetCustomerStep,
  newGetOrderStep,
  newGetProductStep,
  newListCustomersStep,
  newListProductsStep,
  newUpdateCustomerStep,
  newUpdateOrderStep,
  newUpdateProductStep,
  type Connection,
  type CreateCustomerInput,
  type CreateOrderInput,
  type CreateProductInput,
  type Customer,
  type CustomerPage,
  type DeleteCustomerInput,
  type DeleteOrderInput,
  type DeleteProductInput,
  type GetCustomerInput,
  type GetOrderInput,
  type GetProductInput,
  type ListCustomersInput,
  type ListProductsInput,
  type Order,
  type Product,
  type ProductPage,
  type UpdateCustomerInput,
  type UpdateOrderInput,
  type UpdateProductInput,
} from '@superdurable/connector-woocommerce';

const ConnectionName = 'woocommerce';


/** Read an order by its numeric ID. */
export class GetOrderFlow implements Flow<GetOrderInput> {
  private readonly completed = new GetOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceGetOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetOrderInput> {
    const operation = newGetOrderStep<GetOrderInput>({
      stepType: 'WooCommerceGetOrder',
      inputCodec: exactIntegerJSONCodec<GetOrderInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Read an order by its numeric ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the found result."
class GetOrderCompleted implements Step<QueryResult<Order>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Order>>();
  getStepType(): string { return 'WooCommerceGetOrderCompleted'; }
  execute(_context: Context, result: QueryResult<Order>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an order with product line items. */
export class CreateOrderFlow implements Flow<CreateOrderInput> {
  private readonly completed = new CreateOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceCreateOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateOrderInput> {
    const operation = newCreateOrderStep<CreateOrderInput>({
      stepType: 'WooCommerceCreateOrder',
      inputCodec: exactIntegerJSONCodec<CreateOrderInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Create an order with product line items." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the created result."
class CreateOrderCompleted implements Step<MutationResult<Order>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Order>>();
  getStepType(): string { return 'WooCommerceCreateOrderCompleted'; }
  execute(_context: Context, result: MutationResult<Order>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace an order status. */
export class UpdateOrderFlow implements Flow<UpdateOrderInput> {
  private readonly completed = new UpdateOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceUpdateOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateOrderInput> {
    const operation = newUpdateOrderStep<UpdateOrderInput>({
      stepType: 'WooCommerceUpdateOrder',
      inputCodec: exactIntegerJSONCodec<UpdateOrderInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Replace an order status." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the updated result."
class UpdateOrderCompleted implements Step<MutationResult<Order>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Order>>();
  getStepType(): string { return 'WooCommerceUpdateOrderCompleted'; }
  execute(_context: Context, result: MutationResult<Order>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of customers. */
export class ListCustomersFlow implements Flow<ListCustomersInput> {
  private readonly completed = new ListCustomersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceListCustomersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListCustomersInput> {
    const operation = newListCustomersStep<ListCustomersInput>({
      stepType: 'WooCommerceListCustomers',
      inputCodec: exactIntegerJSONCodec<ListCustomersInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Read one page of customers." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the listed result."
class ListCustomersCompleted implements Step<QueryResult<CustomerPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CustomerPage>>();
  getStepType(): string { return 'WooCommerceListCustomersCompleted'; }
  execute(_context: Context, result: QueryResult<CustomerPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one customer by ID. */
export class GetCustomerFlow implements Flow<GetCustomerInput> {
  private readonly completed = new GetCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceGetCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetCustomerInput> {
    const operation = newGetCustomerStep<GetCustomerInput>({
      stepType: 'WooCommerceGetCustomer',
      inputCodec: exactIntegerJSONCodec<GetCustomerInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Read one customer by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the found result."
class GetCustomerCompleted implements Step<QueryResult<Customer>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Customer>>();
  getStepType(): string { return 'WooCommerceGetCustomerCompleted'; }
  execute(_context: Context, result: QueryResult<Customer>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one WooCommerce customer. */
export class CreateCustomerFlow implements Flow<CreateCustomerInput> {
  private readonly completed = new CreateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceCreateCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateCustomerInput> {
    const operation = newCreateCustomerStep<CreateCustomerInput>({
      stepType: 'WooCommerceCreateCustomer',
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Create one WooCommerce customer." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the created result."
class CreateCustomerCompleted implements Step<MutationResult<Customer>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Customer>>();
  getStepType(): string { return 'WooCommerceCreateCustomerCompleted'; }
  execute(_context: Context, result: MutationResult<Customer>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a customer name. */
export class UpdateCustomerFlow implements Flow<UpdateCustomerInput> {
  private readonly completed = new UpdateCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceUpdateCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateCustomerInput> {
    const operation = newUpdateCustomerStep<UpdateCustomerInput>({
      stepType: 'WooCommerceUpdateCustomer',
      inputCodec: exactIntegerJSONCodec<UpdateCustomerInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Replace a customer name." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the updated result."
class UpdateCustomerCompleted implements Step<MutationResult<Customer>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Customer>>();
  getStepType(): string { return 'WooCommerceUpdateCustomerCompleted'; }
  execute(_context: Context, result: MutationResult<Customer>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one customer. */
export class DeleteCustomerFlow implements Flow<DeleteCustomerInput> {
  private readonly completed = new DeleteCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceDeleteCustomerTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteCustomerInput> {
    const operation = newDeleteCustomerStep<DeleteCustomerInput>({
      stepType: 'WooCommerceDeleteCustomer',
      inputCodec: exactIntegerJSONCodec<DeleteCustomerInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Permanently delete one customer." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the deleted result."
class DeleteCustomerCompleted implements Step<MutationResult<Customer>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Customer>>();
  getStepType(): string { return 'WooCommerceDeleteCustomerCompleted'; }
  execute(_context: Context, result: MutationResult<Customer>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one page of products. */
export class ListProductsFlow implements Flow<ListProductsInput> {
  private readonly completed = new ListProductsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceListProductsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListProductsInput> {
    const operation = newListProductsStep<ListProductsInput>({
      stepType: 'WooCommerceListProducts',
      inputCodec: exactIntegerJSONCodec<ListProductsInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Read one page of products." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the listed result."
class ListProductsCompleted implements Step<QueryResult<ProductPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ProductPage>>();
  getStepType(): string { return 'WooCommerceListProductsCompleted'; }
  execute(_context: Context, result: QueryResult<ProductPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one product by ID. */
export class GetProductFlow implements Flow<GetProductInput> {
  private readonly completed = new GetProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceGetProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetProductInput> {
    const operation = newGetProductStep<GetProductInput>({
      stepType: 'WooCommerceGetProduct',
      inputCodec: exactIntegerJSONCodec<GetProductInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Read one product by ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the found result."
class GetProductCompleted implements Step<QueryResult<Product>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Product>>();
  getStepType(): string { return 'WooCommerceGetProductCompleted'; }
  execute(_context: Context, result: QueryResult<Product>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create one simple product. */
export class CreateProductFlow implements Flow<CreateProductInput> {
  private readonly completed = new CreateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceCreateProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateProductInput> {
    const operation = newCreateProductStep<CreateProductInput>({
      stepType: 'WooCommerceCreateProduct',
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Create one simple product." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the created result."
class CreateProductCompleted implements Step<MutationResult<Product>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Product>>();
  getStepType(): string { return 'WooCommerceCreateProductCompleted'; }
  execute(_context: Context, result: MutationResult<Product>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace a product name and price. */
export class UpdateProductFlow implements Flow<UpdateProductInput> {
  private readonly completed = new UpdateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceUpdateProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateProductInput> {
    const operation = newUpdateProductStep<UpdateProductInput>({
      stepType: 'WooCommerceUpdateProduct',
      inputCodec: exactIntegerJSONCodec<UpdateProductInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Replace a product name and price." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the updated result."
class UpdateProductCompleted implements Step<MutationResult<Product>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Product>>();
  getStepType(): string { return 'WooCommerceUpdateProductCompleted'; }
  execute(_context: Context, result: MutationResult<Product>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Permanently delete one product. */
export class DeleteProductFlow implements Flow<DeleteProductInput> {
  private readonly completed = new DeleteProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceDeleteProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteProductInput> {
    const operation = newDeleteProductStep<DeleteProductInput>({
      stepType: 'WooCommerceDeleteProduct',
      inputCodec: exactIntegerJSONCodec<DeleteProductInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Permanently delete one product." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the deleted result."
class DeleteProductCompleted implements Step<MutationResult<Product>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Product>>();
  getStepType(): string { return 'WooCommerceDeleteProductCompleted'; }
  execute(_context: Context, result: MutationResult<Product>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Permanently delete an order. */
export class DeleteOrderFlow implements Flow<DeleteOrderInput> {
  private readonly completed = new DeleteOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'WooCommerceDeleteOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteOrderInput> {
    const operation = newDeleteOrderStep<DeleteOrderInput>({
      stepType: 'WooCommerceDeleteOrder',
      inputCodec: exactIntegerJSONCodec<DeleteOrderInput>(),
      annotations: { groupId: 'woocommerce', groupLabel: 'WooCommerce',
        explanation: "Permanently delete an order." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:woocommerce group-label:"WooCommerce"
// dex:explanation text:"Return the deleted result."
class DeleteOrderCompleted implements Step<MutationResult<Order>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Order>>();
  getStepType(): string { return 'WooCommerceDeleteOrderCompleted'; }
  execute(_context: Context, result: MutationResult<Order>): StepDecision {
    return gracefulComplete(result.value);
  }
}
