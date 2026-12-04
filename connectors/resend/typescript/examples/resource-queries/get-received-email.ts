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
  newGetReceivedEmailStep,
  type Connection,
  type GetReceivedEmailInput,
  exactIntegerJSONCodec,
  type ReceivedEmail,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get received email from Resend. */
export class GetReceivedEmailFlow implements Flow<GetReceivedEmailInput> {
  private readonly complete = new ReturnGetReceivedEmail();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetReceivedEmailStep<GetReceivedEmailInput>({
      stepType: 'GetReceivedEmail',
      annotations: {
        groupId: 'get-received-email',
        groupLabel: 'Resend',
        explanation: 'Get received email from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetReceivedEmail'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetReceivedEmail';
  }
  getSteps(): StepList<GetReceivedEmailInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-received-email group-label:"Resend"
// dex:explanation text:"Return the projected ReceivedEmail."
class ReturnGetReceivedEmail implements Step<QueryResult<ReceivedEmail>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ReceivedEmail>>();
  getStepType(): string {
    return 'ReturnGetReceivedEmail';
  }
  execute(_context: Context, result: QueryResult<ReceivedEmail>): StepDecision {
    return gracefulComplete(result.value);
  }
}
