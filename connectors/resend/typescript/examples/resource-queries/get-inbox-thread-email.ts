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
  newGetInboxThreadEmailStep,
  type Connection,
  type GetInboxThreadEmailInput,
  exactIntegerJSONCodec,
  type InboxThreadEmail,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get inbox thread email from Resend. */
export class GetInboxThreadEmailFlow implements Flow<GetInboxThreadEmailInput> {
  private readonly complete = new ReturnGetInboxThreadEmail();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetInboxThreadEmailStep<GetInboxThreadEmailInput>({
      stepType: 'GetInboxThreadEmail',
      annotations: {
        groupId: 'get-inbox-thread-email',
        groupLabel: 'Resend',
        explanation: 'Get inbox thread email from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetInboxThreadEmail'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetInboxThreadEmail';
  }
  getSteps(): StepList<GetInboxThreadEmailInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-inbox-thread-email group-label:"Resend"
// dex:explanation text:"Return the projected InboxThreadEmail."
class ReturnGetInboxThreadEmail implements Step<QueryResult<InboxThreadEmail>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InboxThreadEmail>>();
  getStepType(): string {
    return 'ReturnGetInboxThreadEmail';
  }
  execute(_context: Context, result: QueryResult<InboxThreadEmail>): StepDecision {
    return gracefulComplete(result.value);
  }
}
