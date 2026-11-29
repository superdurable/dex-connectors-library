// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, gracefulComplete, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { exactIntegerJSONCodec, newListInvoicesStep, type Connection, type ListInvoicesInput, type InvoicePage } from '@superdurable/connector-freshbooks';

const ConnectionName = 'freshbooks';
const resultAttribute = new Attribute<InvoicePage>('freshbooks-typescript-invoice-page', exactIntegerJSONCodec<InvoicePage>());

/** Read one page of FreshBooks invoices. */
export class InvoicePageFlow implements Flow<ListInvoicesInput> {
  private readonly complete = new CompleteInvoicePage();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Invoice connection name differs');
    this.read = newListInvoicesStep<ListInvoicesInput>({
      stepType: 'CallListInvoices',
      annotations: { groupId: 'provider', groupLabel: 'FreshBooks', explanation: 'Read one page of FreshBooks invoices.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, listed: new StepRef('CompleteInvoicePage'),
    });
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'FreshBooksInvoiceListTypeScript'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<ListInvoicesInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the invoice page and complete the Flow."
class CompleteInvoicePage implements Step<QueryResult<InvoicePage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InvoicePage>>();
  getStepType(): string { return 'CompleteInvoicePage'; }
  execute(context: Context, result: QueryResult<InvoicePage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
