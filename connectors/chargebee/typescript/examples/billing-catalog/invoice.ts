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
  newListInvoicesStep,
  newGetInvoiceStep,
  exactIntegerJSONCodec,
  type ListInvoicesInput,
  type GetInvoiceInput,
  type InvoiceStatus,
  type InvoicePage,
  type Connection,
  type Operations,
} from '@superdurable/connector-chargebee';

const connectionName = 'chargebee';
/** Inspect the first invoice from one page, completing immediately if the page is empty. */
export class InspectInvoiceFlow implements Flow<ListInvoicesInput> {
  private readonly select = new SelectInvoice();
  private readonly complete = new ReturnInvoice();
  private readonly page;
  private readonly read;
  /** Bind the list and lookup Steps to the chargebee connection. */
  constructor(connection: Connection<Operations>) {
    this.page = newListInvoicesStep<ListInvoicesInput>({
      stepType: 'ListBillingInvoices',
      annotations: {
        groupId: 'chargebee',
        groupLabel: 'Chargebee',
        explanation: 'Read the requested invoice page.',
      },
      connection,
      connectionName,
      mapToOperationInput: (selection) => selection,
      listed: new StepRef('SelectBillingInvoice'),
    });
    this.read = newGetInvoiceStep<GetInvoiceInput>({
      stepType: 'ReadBillingInvoice',
      annotations: {
        groupId: 'chargebee',
        groupLabel: 'Chargebee',
        explanation: 'Look up the invoice selected from the page.',
      },
      connection,
      connectionName,
      mapToOperationInput: (selection) => selection,
      found: new StepRef('ReturnBillingInvoice'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptChargebeeInspectInvoice';
  }
  getSteps(): StepList<ListInvoicesInput> {
    return StepList.startStep(this.page).otherSteps(this.select, this.read, this.complete);
  }
}

// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Select the first invoice on the requested page."
class SelectInvoice implements Step<QueryResult<InvoicePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InvoicePage>>();
  getStepType(): string {
    return 'SelectBillingInvoice';
  }
  execute(_context: Context, result: QueryResult<InvoicePage>): StepDecision {
    const item = result.value.invoices?.[0];
    if (!item) return gracefulComplete();
    return goTo(new StepRef('ReadBillingInvoice'), { invoiceId: item.id });
  }
}
// dex:group group-id:chargebee group-label:"Chargebee"
// dex:explanation text:"Return the selected invoice metadata."
class ReturnInvoice implements Step<QueryResult<InvoiceStatus>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InvoiceStatus>>();
  getStepType(): string {
    return 'ReturnBillingInvoice';
  }
  execute(_context: Context, result: QueryResult<InvoiceStatus>): StepDecision {
    return gracefulComplete(result.value);
  }
}
