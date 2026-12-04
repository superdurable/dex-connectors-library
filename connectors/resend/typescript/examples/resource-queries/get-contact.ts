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
  newGetContactStep,
  type Connection,
  type GetContactInput,
  type Contact,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get contact from Resend. */
export class GetContactFlow implements Flow<GetContactInput> {
  private readonly complete = new ReturnGetContact();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetContactStep<GetContactInput>({
      stepType: 'GetContact',
      annotations: { groupId: 'get-contact', groupLabel: 'Resend', explanation: 'Get contact from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetContact'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetContact';
  }
  getSteps(): StepList<GetContactInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-contact group-label:"Resend"
// dex:explanation text:"Return the projected Contact."
class ReturnGetContact implements Step<QueryResult<Contact>> {
  getStepType(): string {
    return 'ReturnGetContact';
  }
  execute(_context: Context, result: QueryResult<Contact>): StepDecision {
    return gracefulComplete(result.value);
  }
}
