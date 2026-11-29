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
  newGetEmailStep,
  type Connection,
  type GetEmailInput,
  type Email,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get email from Resend. */
export class GetEmailFlow implements Flow<GetEmailInput> {
  private readonly complete = new ReturnGetEmail();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetEmailStep<GetEmailInput>({
      stepType: 'GetEmail',
      annotations: { groupId: 'get-email', groupLabel: 'Resend', explanation: 'Get email from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetEmail'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetEmail';
  }
  getSteps(): StepList<GetEmailInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-email group-label:"Resend"
// dex:explanation text:"Return the projected Email."
class ReturnGetEmail implements Step<QueryResult<Email>> {
  getStepType(): string {
    return 'ReturnGetEmail';
  }
  execute(_context: Context, result: QueryResult<Email>): StepDecision {
    return gracefulComplete(result.value);
  }
}
