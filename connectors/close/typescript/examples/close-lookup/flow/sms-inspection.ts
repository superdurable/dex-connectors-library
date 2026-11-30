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
  newListSMSStep,
  newGetSMSStep,
  type Connection,
  type Operations,
  type GetSMSInput,
  type SMSPage,
  type SMSActivity,
} from '@superdurable/connector-close';

interface SMSPageSelection {
  leadId: string;
  skip?: number;
  limit?: number;
}

const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the first result when the page contains records."
class SelectSMS implements Step<QueryResult<SMSPage>> {
  readonly inputCodec = jsonCodec<QueryResult<SMSPage>>();
  getStepType(): string {
    return 'SelectSMS';
  }
  execute(_context: Context, result: QueryResult<SMSPage>): StepDecision {
    const first = result.value.messages?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetSMS'), { smsId: first.id });
  }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnSMS implements Step<QueryResult<SMSActivity>> {
  readonly inputCodec = jsonCodec<QueryResult<SMSActivity>>();
  getStepType(): string {
    return 'ReturnSMS';
  }
  execute(_context: Context, result: QueryResult<SMSActivity>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first SMS message on a selected page. */
export class SMSInspectionFlow implements Flow<SMSPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectSMS();
  private readonly complete = new ReturnSMS();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection<Pick<Operations, 'listSMS' | 'getSMS'>>) {
    this.page = newListSMSStep<SMSPageSelection>({
      stepType: 'ListSMS',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectSMS'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Read the selected page of SMS messages.',
      },
    });
    this.detail = newGetSMSStep<GetSMSInput>({
      stepType: 'GetSMS',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnSMS'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Look up the selected SMS message by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'CloseSMSInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<SMSPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
