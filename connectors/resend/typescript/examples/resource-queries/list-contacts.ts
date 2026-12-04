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
  newListContactsStep,
  type Connection,
  type ListContactsInput,
  type ContactPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List contacts from Resend. */
export class ListContactsFlow implements Flow<ListContactsInput> {
  private readonly complete = new ReturnListContacts();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListContactsStep<ListContactsInput>({
      stepType: 'ListContacts',
      annotations: {
        groupId: 'list-contacts',
        groupLabel: 'Resend',
        explanation: 'List contacts from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListContacts'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListContacts';
  }
  getSteps(): StepList<ListContactsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-contacts group-label:"Resend"
// dex:explanation text:"Return the projected ContactPage."
class ReturnListContacts implements Step<QueryResult<ContactPage>> {
  getStepType(): string {
    return 'ReturnListContacts';
  }
  execute(_context: Context, result: QueryResult<ContactPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
