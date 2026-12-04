// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CustomerIDInput,
  type CustomerPage,
  type DiscountIDInput,
  type DiscountPage,
  type ListCustomersInput,
  type ListDiscountsInput,
  type ListPricesInput,
  type ListProductsInput,
  type ListSubscriptionsInput,
  type ListTransactionsInput,
  type PaddleCustomer,
  type PaddleDiscount,
  type PaddlePrice,
  type PaddleProduct,
  type PaddleSubscription,
  type PriceIDInput,
  type PricePage,
  type ProductIDInput,
  type ProductPage,
  type SubscriptionIDInput,
  type SubscriptionPage,
  type TransactionPage,
  newListCustomersStep,
  newGetCustomerStep,
  newListDiscountsStep,
  newGetDiscountStep,
  newListProductsStep,
  newGetProductStep,
  newListPricesStep,
  newGetPriceStep,
  newListTransactionsStep,
  newListSubscriptionsStep,
  newGetSubscriptionStep,
} from '@superdurable/connector-paddle';

const ConnectionName = 'paddle';


/** List Paddle customers. */
export class ListCustomersFlow implements Flow<ListCustomersInput> {
  private readonly completed = new ListCustomersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleListCustomersTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<ListCustomersInput> {
    const operation = newListCustomersStep<ListCustomersInput>({
      stepType: 'PaddleListCustomers',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "List Paddle customers." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ListCustomersCompleted implements Step<QueryResult<CustomerPage>> {
  getStepType(): string { return 'PaddleListCustomersCompleted'; }
  execute(context: Context, result: QueryResult<CustomerPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Paddle customer. */
export class GetCustomerFlow implements Flow<CustomerIDInput> {
  private readonly completed = new GetCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleGetCustomerTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<CustomerIDInput> {
    const operation = newGetCustomerStep<CustomerIDInput>({
      stepType: 'PaddleGetCustomer',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Read Paddle customer." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class GetCustomerCompleted implements Step<QueryResult<PaddleCustomer>> {
  getStepType(): string { return 'PaddleGetCustomerCompleted'; }
  execute(context: Context, result: QueryResult<PaddleCustomer>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Paddle discounts. */
export class ListDiscountsFlow implements Flow<ListDiscountsInput> {
  private readonly completed = new ListDiscountsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleListDiscountsTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<ListDiscountsInput> {
    const operation = newListDiscountsStep<ListDiscountsInput>({
      stepType: 'PaddleListDiscounts',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "List Paddle discounts." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ListDiscountsCompleted implements Step<QueryResult<DiscountPage>> {
  getStepType(): string { return 'PaddleListDiscountsCompleted'; }
  execute(context: Context, result: QueryResult<DiscountPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Paddle discount. */
export class GetDiscountFlow implements Flow<DiscountIDInput> {
  private readonly completed = new GetDiscountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleGetDiscountTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<DiscountIDInput> {
    const operation = newGetDiscountStep<DiscountIDInput>({
      stepType: 'PaddleGetDiscount',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Read Paddle discount." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class GetDiscountCompleted implements Step<QueryResult<PaddleDiscount>> {
  getStepType(): string { return 'PaddleGetDiscountCompleted'; }
  execute(context: Context, result: QueryResult<PaddleDiscount>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Paddle products. */
export class ListProductsFlow implements Flow<ListProductsInput> {
  private readonly completed = new ListProductsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleListProductsTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<ListProductsInput> {
    const operation = newListProductsStep<ListProductsInput>({
      stepType: 'PaddleListProducts',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "List Paddle products." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ListProductsCompleted implements Step<QueryResult<ProductPage>> {
  getStepType(): string { return 'PaddleListProductsCompleted'; }
  execute(context: Context, result: QueryResult<ProductPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Paddle product. */
export class GetProductFlow implements Flow<ProductIDInput> {
  private readonly completed = new GetProductCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleGetProductTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<ProductIDInput> {
    const operation = newGetProductStep<ProductIDInput>({
      stepType: 'PaddleGetProduct',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Read Paddle product." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class GetProductCompleted implements Step<QueryResult<PaddleProduct>> {
  getStepType(): string { return 'PaddleGetProductCompleted'; }
  execute(context: Context, result: QueryResult<PaddleProduct>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Paddle prices. */
export class ListPricesFlow implements Flow<ListPricesInput> {
  private readonly completed = new ListPricesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleListPricesTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<ListPricesInput> {
    const operation = newListPricesStep<ListPricesInput>({
      stepType: 'PaddleListPrices',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "List Paddle prices." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ListPricesCompleted implements Step<QueryResult<PricePage>> {
  getStepType(): string { return 'PaddleListPricesCompleted'; }
  execute(context: Context, result: QueryResult<PricePage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Paddle price. */
export class GetPriceFlow implements Flow<PriceIDInput> {
  private readonly completed = new GetPriceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleGetPriceTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<PriceIDInput> {
    const operation = newGetPriceStep<PriceIDInput>({
      stepType: 'PaddleGetPrice',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Read Paddle price." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class GetPriceCompleted implements Step<QueryResult<PaddlePrice>> {
  getStepType(): string { return 'PaddleGetPriceCompleted'; }
  execute(context: Context, result: QueryResult<PaddlePrice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Paddle transactions. */
export class ListTransactionsFlow implements Flow<ListTransactionsInput> {
  private readonly completed = new ListTransactionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleListTransactionsTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<ListTransactionsInput> {
    const operation = newListTransactionsStep<ListTransactionsInput>({
      stepType: 'PaddleListTransactions',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "List Paddle transactions." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ListTransactionsCompleted implements Step<QueryResult<TransactionPage>> {
  getStepType(): string { return 'PaddleListTransactionsCompleted'; }
  execute(context: Context, result: QueryResult<TransactionPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List Paddle subscriptions. */
export class ListSubscriptionsFlow implements Flow<ListSubscriptionsInput> {
  private readonly completed = new ListSubscriptionsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleListSubscriptionsTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<ListSubscriptionsInput> {
    const operation = newListSubscriptionsStep<ListSubscriptionsInput>({
      stepType: 'PaddleListSubscriptions',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "List Paddle subscriptions." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class ListSubscriptionsCompleted implements Step<QueryResult<SubscriptionPage>> {
  getStepType(): string { return 'PaddleListSubscriptionsCompleted'; }
  execute(context: Context, result: QueryResult<SubscriptionPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read Paddle subscription. */
export class GetSubscriptionFlow implements Flow<SubscriptionIDInput> {
  private readonly completed = new GetSubscriptionCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'PaddleGetSubscriptionTypeScript'; }
  /** Register the Paddle operation and completion Steps. */
  getSteps(): StepList<SubscriptionIDInput> {
    const operation = newGetSubscriptionStep<SubscriptionIDInput>({
      stepType: 'PaddleGetSubscription',
      annotations: { groupId: 'paddle', groupLabel: 'Paddle', explanation: "Read Paddle subscription." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:paddle group-label:"Paddle"
// dex:explanation text:"Return the successful result."
class GetSubscriptionCompleted implements Step<QueryResult<PaddleSubscription>> {
  getStepType(): string { return 'PaddleGetSubscriptionCompleted'; }
  execute(context: Context, result: QueryResult<PaddleSubscription>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
