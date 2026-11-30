// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListContactsStep,
  newGetContactStep,
  type Connection,
  type Operations,
  type GetContactInput,
  type ContactPage,
  type Contact,
} from '@superdurable/connector-close';

interface ContactPageSelection {
  leadId: string;
  skip?: number;
  limit?: number;
}

const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the first result when the page contains records."
class SelectContact implements Step<QueryResult<ContactPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ContactPage>>();
  getStepType(): string {
    return 'SelectContact';
  }
  execute(_context: Context, result: QueryResult<ContactPage>): StepDecision {
    const first = result.value.contacts?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetContact'), { contactId: first.id });
  }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnContact implements Step<QueryResult<Contact>> {
  readonly inputCodec = jsonCodec<QueryResult<Contact>>();
  getStepType(): string {
    return 'ReturnContact';
  }
  execute(_context: Context, result: QueryResult<Contact>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first contact on a selected page. */
export class ContactInspectionFlow implements Flow<ContactPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectContact();
  private readonly complete = new ReturnContact();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection<Pick<Operations, 'listContacts' | 'getContact'>>) {
    this.page = newListContactsStep<ContactPageSelection>({
      stepType: 'ListContacts',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectContact'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Read the selected page of contacts.',
      },
    });
    this.detail = newGetContactStep<GetContactInput>({
      stepType: 'GetContact',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnContact'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Look up the selected contact by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'CloseContactInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<ContactPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
