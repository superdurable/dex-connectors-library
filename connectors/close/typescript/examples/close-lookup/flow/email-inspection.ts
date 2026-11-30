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
  newListEmailsStep,
  newGetEmailStep,
  type Connection,
  type Operations,
  type GetEmailInput,
  type EmailPage,
  type EmailActivity,
} from '@superdurable/connector-close';

interface EmailPageSelection {
  leadId: string;
  skip?: number;
  limit?: number;
}

const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the first result when the page contains records."
class SelectEmail implements Step<QueryResult<EmailPage>> {
  readonly inputCodec = jsonCodec<QueryResult<EmailPage>>();
  getStepType(): string {
    return 'SelectEmail';
  }
  execute(_context: Context, result: QueryResult<EmailPage>): StepDecision {
    const first = result.value.emails?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetEmail'), { emailId: first.id });
  }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnEmail implements Step<QueryResult<EmailActivity>> {
  readonly inputCodec = jsonCodec<QueryResult<EmailActivity>>();
  getStepType(): string {
    return 'ReturnEmail';
  }
  execute(_context: Context, result: QueryResult<EmailActivity>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first email on a selected page. */
export class EmailInspectionFlow implements Flow<EmailPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectEmail();
  private readonly complete = new ReturnEmail();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection<Pick<Operations, 'listEmails' | 'getEmail'>>) {
    this.page = newListEmailsStep<EmailPageSelection>({
      stepType: 'ListEmails',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectEmail'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Read the selected page of emails.',
      },
    });
    this.detail = newGetEmailStep<GetEmailInput>({
      stepType: 'GetEmail',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnEmail'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Look up the selected email by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'CloseEmailInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<EmailPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
