// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  gracefulComplete,
  type Context,
  type Flow,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListSegmentContactsStep,
  type Connection,
  type ListSegmentContactsInput,
  type ContactPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List segment contacts from Resend. */
export class ListSegmentContactsFlow implements Flow<ListSegmentContactsInput> {
  private readonly complete = new ReturnListSegmentContacts();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListSegmentContactsStep<ListSegmentContactsInput>({
      stepType: 'ListSegmentContacts',
      annotations: {
        groupId: 'list-segment-contacts',
        groupLabel: 'Resend',
        explanation: 'List segment contacts from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListSegmentContacts'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListSegmentContacts';
  }
  getSteps(): StepList<ListSegmentContactsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-segment-contacts group-label:"Resend"
// dex:explanation text:"Return the projected ContactPage."
class ReturnListSegmentContacts implements Step<QueryResult<ContactPage>> {
  getStepType(): string {
    return 'ReturnListSegmentContacts';
  }
  execute(_context: Context, result: QueryResult<ContactPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
