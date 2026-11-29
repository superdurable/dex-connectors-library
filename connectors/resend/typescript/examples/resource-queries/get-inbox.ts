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
  newGetInboxStep,
  type Connection,
  type GetInboxInput,
  exactIntegerJSONCodec,
  type Inbox,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get inbox from Resend. */
export class GetInboxFlow implements Flow<GetInboxInput> {
  private readonly complete = new ReturnGetInbox();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetInboxStep<GetInboxInput>({
      stepType: 'GetInbox',
      annotations: { groupId: 'get-inbox', groupLabel: 'Resend', explanation: 'Get inbox from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetInbox'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetInbox';
  }
  getSteps(): StepList<GetInboxInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-inbox group-label:"Resend"
// dex:explanation text:"Return the projected Inbox."
class ReturnGetInbox implements Step<QueryResult<Inbox>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<Inbox>>();
  getStepType(): string {
    return 'ReturnGetInbox';
  }
  execute(_context: Context, result: QueryResult<Inbox>): StepDecision {
    return gracefulComplete(result.value);
  }
}
