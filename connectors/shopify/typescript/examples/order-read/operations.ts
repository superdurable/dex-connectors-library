// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { MutationResult, QueryResult } from '@superdurable/connectors-sdk';
import {
  exactIntegerJSONCodec,
  newCountOrdersStep,
  newCreateOrderStep,
  newCreateProductStep,
  newDeleteOrderStep,
  newDeleteProductStep,
  newGetProductStep,
  newListOrdersStep,
  newListProductsStep,
  newUpdateOrderStep,
  newUpdateProductStep,
  type Connection,
  type CountOrdersInput,
  type CreateOrderInput,
  type CreateProductInput,
  type DeleteOrderInput,
  type DeleteProductInput,
  type DeletedOrder,
  type DeletedProduct,
  type GetProductInput,
  type ListOrdersInput,
  type ListProductsInput,
  type Order,
  type OrderCount,
  type OrderPage,
  type Product,
  type ProductPage,
  type UpdateOrderInput,
  type UpdateProductInput,
} from '@superdurable/connector-shopify';
const ConnectionName = 'shopify-orders';


/** Read a filtered page of Shopify orders and its next cursor. */
export class ListOrdersFlow implements Flow<ListOrdersInput> {
  private readonly completed = new ListOrdersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyListOrdersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListOrdersInput> {
    const operation = newListOrdersStep<ListOrdersInput>({
      stepType: 'ShopifyListOrders',
      inputCodec: exactIntegerJSONCodec<ListOrdersInput>(),
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Read a filtered page of Shopify orders and its next cursor." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the listed result."
class ListOrdersCompleted implements Step<QueryResult<OrderPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<OrderPage>>();
  getStepType(): string { return 'ShopifyListOrdersCompleted'; }
  execute(_context: Context, result: QueryResult<OrderPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Count Shopify orders with an optional status filter. */
export class CountOrdersFlow implements Flow<CountOrdersInput> {
  private readonly completed = new CountOrdersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyCountOrdersTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CountOrdersInput> {
    const operation = newCountOrdersStep<CountOrdersInput>({
      stepType: 'ShopifyCountOrders',
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Count Shopify orders with an optional status filter." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      counted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the counted result."
class CountOrdersCompleted implements Step<QueryResult<OrderCount>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<OrderCount>>();
  getStepType(): string { return 'ShopifyCountOrdersCompleted'; }
  execute(_context: Context, result: QueryResult<OrderCount>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create an unpaid Shopify order without sending a receipt. */
export class CreateOrderFlow implements Flow<CreateOrderInput> {
  private readonly completed = new CreateOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyCreateOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateOrderInput> {
    const operation = newCreateOrderStep<CreateOrderInput>({
      stepType: 'ShopifyCreateOrder',
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Create an unpaid Shopify order without sending a receipt." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the created result."
class CreateOrderCompleted implements Step<MutationResult<Order>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Order>>();
  getStepType(): string { return 'ShopifyCreateOrderCompleted'; }
  execute(_context: Context, result: MutationResult<Order>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace an order note and tags. Requires write_orders. */
export class UpdateOrderFlow implements Flow<UpdateOrderInput> {
  private readonly completed = new UpdateOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyUpdateOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateOrderInput> {
    const operation = newUpdateOrderStep<UpdateOrderInput>({
      stepType: 'ShopifyUpdateOrder',
      inputCodec: exactIntegerJSONCodec<UpdateOrderInput>(),
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Replace an order note and tags. Requires write_orders." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the updated result."
class UpdateOrderCompleted implements Step<MutationResult<Order>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Order>>();
  getStepType(): string { return 'ShopifyUpdateOrderCompleted'; }
  execute(_context: Context, result: MutationResult<Order>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one order. Requires write_orders. */
export class DeleteOrderFlow implements Flow<DeleteOrderInput> {
  private readonly completed = new DeleteOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyDeleteOrderTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteOrderInput> {
    const operation = newDeleteOrderStep<DeleteOrderInput>({
      stepType: 'ShopifyDeleteOrder',
      inputCodec: exactIntegerJSONCodec<DeleteOrderInput>(),
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Delete one order. Requires write_orders." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the deleted result."
class DeleteOrderCompleted implements Step<MutationResult<DeletedOrder>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedOrder>>();
  getStepType(): string { return 'ShopifyDeleteOrderCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedOrder>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read one Shopify product. Requires read_products or write_products. */
export class GetProductFlow implements Flow<GetProductInput> {
  private readonly completed = new GetProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyGetProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<GetProductInput> {
    const operation = newGetProductStep<GetProductInput>({
      stepType: 'ShopifyGetProduct',
      inputCodec: exactIntegerJSONCodec<GetProductInput>(),
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Read one Shopify product. Requires read_products or write_products." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the found result."
class GetProductCompleted implements Step<QueryResult<Product>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Product>>();
  getStepType(): string { return 'ShopifyGetProductCompleted'; }
  execute(_context: Context, result: QueryResult<Product>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Read a filtered Shopify product page and its next cursor. */
export class ListProductsFlow implements Flow<ListProductsInput> {
  private readonly completed = new ListProductsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyListProductsTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<ListProductsInput> {
    const operation = newListProductsStep<ListProductsInput>({
      stepType: 'ShopifyListProducts',
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Read a filtered Shopify product page and its next cursor." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the listed result."
class ListProductsCompleted implements Step<QueryResult<ProductPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ProductPage>>();
  getStepType(): string { return 'ShopifyListProductsCompleted'; }
  execute(_context: Context, result: QueryResult<ProductPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Create a Shopify product. Requires write_products. */
export class CreateProductFlow implements Flow<CreateProductInput> {
  private readonly completed = new CreateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyCreateProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<CreateProductInput> {
    const operation = newCreateProductStep<CreateProductInput>({
      stepType: 'ShopifyCreateProduct',
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Create a Shopify product. Requires write_products." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      created: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the created result."
class CreateProductCompleted implements Step<MutationResult<Product>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Product>>();
  getStepType(): string { return 'ShopifyCreateProductCompleted'; }
  execute(_context: Context, result: MutationResult<Product>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Replace selected Shopify product fields. Requires write_products. */
export class UpdateProductFlow implements Flow<UpdateProductInput> {
  private readonly completed = new UpdateProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyUpdateProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<UpdateProductInput> {
    const operation = newUpdateProductStep<UpdateProductInput>({
      stepType: 'ShopifyUpdateProduct',
      inputCodec: exactIntegerJSONCodec<UpdateProductInput>(),
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Replace selected Shopify product fields. Requires write_products." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      updated: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the updated result."
class UpdateProductCompleted implements Step<MutationResult<Product>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<Product>>();
  getStepType(): string { return 'ShopifyUpdateProductCompleted'; }
  execute(_context: Context, result: MutationResult<Product>): StepDecision {
    return gracefulComplete(result.value);
  }
}


/** Delete one Shopify product. Requires write_products. */
export class DeleteProductFlow implements Flow<DeleteProductInput> {
  private readonly completed = new DeleteProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow type. */
  getFlowType(): string { return 'ShopifyDeleteProductTypeScript'; }
  /** Run the operation and return its result. */
  getSteps(): StepList<DeleteProductInput> {
    const operation = newDeleteProductStep<DeleteProductInput>({
      stepType: 'ShopifyDeleteProduct',
      inputCodec: exactIntegerJSONCodec<DeleteProductInput>(),
      annotations: { groupId: 'shopify', groupLabel: 'Shopify',
        explanation: "Delete one Shopify product. Requires write_products." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      deleted: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:shopify group-label:"Shopify"
// dex:explanation text:"Return the deleted result."
class DeleteProductCompleted implements Step<MutationResult<DeletedProduct>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedProduct>>();
  getStepType(): string { return 'ShopifyDeleteProductCompleted'; }
  execute(_context: Context, result: MutationResult<DeletedProduct>): StepDecision {
    return gracefulComplete(result.value);
  }
}
