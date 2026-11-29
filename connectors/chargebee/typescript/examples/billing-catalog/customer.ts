// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListCustomersStep,
  newGetCustomerStep,
  exactIntegerJSONCodec,
  type ListCustomersInput,
  type GetCustomerInput,
  type CustomerIdentity,
  type CustomerPage,
  type Connection,
  type Operations,
} from '@superdurable/connector-chargebee';

const connectionName = 'chargebee';
/** Inspect the first customer from one page, completing immediately if the page is empty. */
export class InspectCustomerFlow implements Flow<ListCustomersInput> {
  private readonly select = new SelectCustomer();
  private readonly complete = new ReturnCustomer();
  private readonly page;
  private readonly read;
  /** Bind the list and lookup Steps to the chargebee connection. */
  constructor(connection: Connection<Operations>) {
    this.page = newListCustomersStep<ListCustomersInput>({
      stepType: 'ListBillingCustomers',
      annotations: {
        groupId: 'chargebee',
        groupLabel: 'Chargebee',
        explanation: 'Read the requested customer page.',
      },
      connection,
      connectionName,
      mapToOperationInput: (selection) => selection,
      listed: new StepRef('SelectBillingCustomer'),
    });
    this.read = newGetCustomerStep<GetCustomerInput>({
      stepType: 'ReadBillingCustomer',
      annotations: {
        groupId: 'chargebee',
        groupLabel: 'Chargebee',
        explanation: 'Look up the customer selected from the page.',
      },
      connection,
      connectionName,
      mapToOperationInput: (selection) => selection,
      found: new StepRef('ReturnBillingCustomer'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptChargebeeInspectCustomer';
  }
  getSteps(): StepList<ListCustomersInput> {
    return StepList.startStep(this.page).otherSteps(this.select, this.read, this.complete);
  }
}

// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Select the first customer on the requested page."
class SelectCustomer implements Step<QueryResult<CustomerPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CustomerPage>>();
  getStepType(): string {
    return 'SelectBillingCustomer';
  }
  execute(_context: Context, result: QueryResult<CustomerPage>): StepDecision {
    const item = result.value.customers?.[0];
    if (!item) return gracefulComplete();
    return goTo(new StepRef('ReadBillingCustomer'), { customerId: item.id });
  }
}
// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Return the selected customer metadata."
class ReturnCustomer implements Step<QueryResult<CustomerIdentity>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<CustomerIdentity>>();
  getStepType(): string {
    return 'ReturnBillingCustomer';
  }
  execute(_context: Context, result: QueryResult<CustomerIdentity>): StepDecision {
    return gracefulComplete(result.value);
  }
}
