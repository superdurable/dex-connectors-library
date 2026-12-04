// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  type Connection,
  type CatalogObject,
  type CatalogPage,
  type Customer,
  type CustomerPage,
  type GetCatalogObjectInput,
  type GetCustomerInput,
  type GetInvoiceInput,
  type GetLocationInput,
  type GetOrderInput,
  type GetRefundInput,
  type InventoryCounts,
  type Invoice,
  type InvoicePage,
  type ListCatalogObjectsInput,
  type ListCustomersInput,
  type ListInvoicesInput,
  type ListLocationsInput,
  type ListRefundsInput,
  type Location,
  type LocationList,
  type Order,
  type OrderPage,
  type Refund,
  type RefundPage,
  type RetrieveInventoryCountInput,
  type SearchCatalogObjectsInput,
  type SearchCustomersInput,
  type SearchOrdersInput,
  newListRefundsStep,
  newGetRefundStep,
  newListCustomersStep,
  newSearchCustomersStep,
  newGetCustomerStep,
  newSearchOrdersStep,
  newGetOrderStep,
  newListCatalogObjectsStep,
  newSearchCatalogObjectsStep,
  newGetCatalogObjectStep,
  newRetrieveInventoryCountStep,
  newListInvoicesStep,
  newGetInvoiceStep,
  newListLocationsStep,
  newGetLocationStep,
} from '@superdurable/connector-square';

const ConnectionName = 'square';


/** List one page of Square payment refunds. */
export class ListRefundsFlow implements Flow<ListRefundsInput> {
  private readonly completed = new ListRefundsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareListRefundsTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<ListRefundsInput> {
    const operation = newListRefundsStep<ListRefundsInput>({
      stepType: 'SquareListRefunds',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "List one page of Square payment refunds." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class ListRefundsCompleted implements Step<QueryResult<RefundPage>> {
  getStepType(): string { return 'SquareListRefundsCompleted'; }
  execute(context: Context, result: QueryResult<RefundPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Square payment refund. */
export class GetRefundFlow implements Flow<GetRefundInput> {
  private readonly completed = new GetRefundCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareGetRefundTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<GetRefundInput> {
    const operation = newGetRefundStep<GetRefundInput>({
      stepType: 'SquareGetRefund',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Read one Square payment refund." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class GetRefundCompleted implements Step<QueryResult<Refund>> {
  getStepType(): string { return 'SquareGetRefundCompleted'; }
  execute(context: Context, result: QueryResult<Refund>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one page of Square customers. */
export class ListCustomersFlow implements Flow<ListCustomersInput> {
  private readonly completed = new ListCustomersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareListCustomersTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<ListCustomersInput> {
    const operation = newListCustomersStep<ListCustomersInput>({
      stepType: 'SquareListCustomers',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "List one page of Square customers." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class ListCustomersCompleted implements Step<QueryResult<CustomerPage>> {
  getStepType(): string { return 'SquareListCustomersCompleted'; }
  execute(context: Context, result: QueryResult<CustomerPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Search Square customers by email or reference ID. */
export class SearchCustomersFlow implements Flow<SearchCustomersInput> {
  private readonly completed = new SearchCustomersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareSearchCustomersTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<SearchCustomersInput> {
    const operation = newSearchCustomersStep<SearchCustomersInput>({
      stepType: 'SquareSearchCustomers',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Search Square customers by email or reference ID." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class SearchCustomersCompleted implements Step<QueryResult<CustomerPage>> {
  getStepType(): string { return 'SquareSearchCustomersCompleted'; }
  execute(context: Context, result: QueryResult<CustomerPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Square customer. */
export class GetCustomerFlow implements Flow<GetCustomerInput> {
  private readonly completed = new GetCustomerCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareGetCustomerTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<GetCustomerInput> {
    const operation = newGetCustomerStep<GetCustomerInput>({
      stepType: 'SquareGetCustomer',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Read one Square customer." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class GetCustomerCompleted implements Step<QueryResult<Customer>> {
  getStepType(): string { return 'SquareGetCustomerCompleted'; }
  execute(context: Context, result: QueryResult<Customer>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Search one page of Square orders for a location. */
export class SearchOrdersFlow implements Flow<SearchOrdersInput> {
  private readonly completed = new SearchOrdersCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareSearchOrdersTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<SearchOrdersInput> {
    const operation = newSearchOrdersStep<SearchOrdersInput>({
      stepType: 'SquareSearchOrders',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Search one page of Square orders for a location." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class SearchOrdersCompleted implements Step<QueryResult<OrderPage>> {
  getStepType(): string { return 'SquareSearchOrdersCompleted'; }
  execute(context: Context, result: QueryResult<OrderPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Square order. */
export class GetOrderFlow implements Flow<GetOrderInput> {
  private readonly completed = new GetOrderCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareGetOrderTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<GetOrderInput> {
    const operation = newGetOrderStep<GetOrderInput>({
      stepType: 'SquareGetOrder',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Read one Square order." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class GetOrderCompleted implements Step<QueryResult<Order>> {
  getStepType(): string { return 'SquareGetOrderCompleted'; }
  execute(context: Context, result: QueryResult<Order>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one page of Square catalog items. */
export class ListCatalogObjectsFlow implements Flow<ListCatalogObjectsInput> {
  private readonly completed = new ListCatalogObjectsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareListCatalogObjectsTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<ListCatalogObjectsInput> {
    const operation = newListCatalogObjectsStep<ListCatalogObjectsInput>({
      stepType: 'SquareListCatalogObjects',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "List one page of Square catalog items." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class ListCatalogObjectsCompleted implements Step<QueryResult<CatalogPage>> {
  getStepType(): string { return 'SquareListCatalogObjectsCompleted'; }
  execute(context: Context, result: QueryResult<CatalogPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Search Square catalog items by text. */
export class SearchCatalogObjectsFlow implements Flow<SearchCatalogObjectsInput> {
  private readonly completed = new SearchCatalogObjectsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareSearchCatalogObjectsTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<SearchCatalogObjectsInput> {
    const operation = newSearchCatalogObjectsStep<SearchCatalogObjectsInput>({
      stepType: 'SquareSearchCatalogObjects',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Search Square catalog items by text." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class SearchCatalogObjectsCompleted implements Step<QueryResult<CatalogPage>> {
  getStepType(): string { return 'SquareSearchCatalogObjectsCompleted'; }
  execute(context: Context, result: QueryResult<CatalogPage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Square catalog object. */
export class GetCatalogObjectFlow implements Flow<GetCatalogObjectInput> {
  private readonly completed = new GetCatalogObjectCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareGetCatalogObjectTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<GetCatalogObjectInput> {
    const operation = newGetCatalogObjectStep<GetCatalogObjectInput>({
      stepType: 'SquareGetCatalogObject',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Read one Square catalog object." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class GetCatalogObjectCompleted implements Step<QueryResult<CatalogObject>> {
  getStepType(): string { return 'SquareGetCatalogObjectCompleted'; }
  execute(context: Context, result: QueryResult<CatalogObject>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read inventory counts for one catalog variation and optional location. */
export class RetrieveInventoryCountFlow implements Flow<RetrieveInventoryCountInput> {
  private readonly completed = new RetrieveInventoryCountCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareRetrieveInventoryCountTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<RetrieveInventoryCountInput> {
    const operation = newRetrieveInventoryCountStep<RetrieveInventoryCountInput>({
      stepType: 'SquareRetrieveInventoryCount',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Read inventory counts for one catalog variation and optional location." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class RetrieveInventoryCountCompleted implements Step<QueryResult<InventoryCounts>> {
  getStepType(): string { return 'SquareRetrieveInventoryCountCompleted'; }
  execute(context: Context, result: QueryResult<InventoryCounts>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List one page of invoices at a Square location. */
export class ListInvoicesFlow implements Flow<ListInvoicesInput> {
  private readonly completed = new ListInvoicesCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareListInvoicesTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<ListInvoicesInput> {
    const operation = newListInvoicesStep<ListInvoicesInput>({
      stepType: 'SquareListInvoices',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "List one page of invoices at a Square location." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class ListInvoicesCompleted implements Step<QueryResult<InvoicePage>> {
  getStepType(): string { return 'SquareListInvoicesCompleted'; }
  execute(context: Context, result: QueryResult<InvoicePage>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one Square invoice. */
export class GetInvoiceFlow implements Flow<GetInvoiceInput> {
  private readonly completed = new GetInvoiceCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareGetInvoiceTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<GetInvoiceInput> {
    const operation = newGetInvoiceStep<GetInvoiceInput>({
      stepType: 'SquareGetInvoice',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Read one Square invoice." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class GetInvoiceCompleted implements Step<QueryResult<Invoice>> {
  getStepType(): string { return 'SquareGetInvoiceCompleted'; }
  execute(context: Context, result: QueryResult<Invoice>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** List seller locations and their IDs. */
export class ListLocationsFlow implements Flow<ListLocationsInput> {
  private readonly completed = new ListLocationsCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareListLocationsTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<ListLocationsInput> {
    const operation = newListLocationsStep<ListLocationsInput>({
      stepType: 'SquareListLocations',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "List seller locations and their IDs." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      listed: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class ListLocationsCompleted implements Step<QueryResult<LocationList>> {
  getStepType(): string { return 'SquareListLocationsCompleted'; }
  execute(context: Context, result: QueryResult<LocationList>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}


/** Read one seller location and its details. */
export class GetLocationFlow implements Flow<GetLocationInput> {
  private readonly completed = new GetLocationCompleted();
  /** Bind the named provider connection. */
  constructor(private readonly connection: Connection) {}
  /** Return the stable example Flow identity. */
  getFlowType(): string { return 'SquareGetLocationTypeScript'; }
  /** Register the Square operation and completion Steps. */
  getSteps(): StepList<GetLocationInput> {
    const operation = newGetLocationStep<GetLocationInput>({
      stepType: 'SquareGetLocation',
      annotations: { groupId: 'square', groupLabel: 'Square', explanation: "Read one seller location and its details." },
      connection: this.connection,
      connectionName: ConnectionName,
      mapToOperationInput: input => input,
      found: this.completed,
    });
    return StepList.startStep(operation).otherSteps(this.completed);
  }
}

// dex:group group-id:square group-label:"Square"
// dex:explanation text:"Return the successful result."
class GetLocationCompleted implements Step<QueryResult<Location>> {
  getStepType(): string { return 'SquareGetLocationCompleted'; }
  execute(context: Context, result: QueryResult<Location>): StepDecision {
    void context;
    return gracefulComplete(result.value);
  }
}
