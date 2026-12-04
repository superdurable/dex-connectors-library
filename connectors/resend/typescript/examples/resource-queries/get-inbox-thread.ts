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
  newGetInboxThreadStep,
  type Connection,
  type GetInboxThreadInput,
  type InboxThreadReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get inbox thread from Resend. */
export class GetInboxThreadFlow implements Flow<GetInboxThreadInput> {
  private readonly complete = new ReturnGetInboxThread();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetInboxThreadStep<GetInboxThreadInput>({
      stepType: 'GetInboxThread',
      annotations: {
        groupId: 'get-inbox-thread',
        groupLabel: 'Resend',
        explanation: 'Get inbox thread from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetInboxThread'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetInboxThread';
  }
  getSteps(): StepList<GetInboxThreadInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-inbox-thread group-label:"Resend"
// dex:explanation text:"Return the projected InboxThreadReference."
class ReturnGetInboxThread implements Step<QueryResult<InboxThreadReference>> {
  getStepType(): string {
    return 'ReturnGetInboxThread';
  }
  execute(_context: Context, result: QueryResult<InboxThreadReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
