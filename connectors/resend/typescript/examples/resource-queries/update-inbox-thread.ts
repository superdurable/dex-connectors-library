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
import type { MutationResult } from '@superdurable/connectors-sdk';
import {
  newUpdateInboxThreadStep,
  type Connection,
  type UpdateInboxThreadInput,
  exactIntegerJSONCodec,
  type InboxThreadReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update inbox thread in Resend. */
export class UpdateInboxThreadFlow implements Flow<UpdateInboxThreadInput> {
  private readonly complete = new ReturnUpdateInboxThread();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateInboxThreadStep<UpdateInboxThreadInput>({
      stepType: 'UpdateInboxThread',
      annotations: {
        groupId: 'update-inbox-thread',
        groupLabel: 'Resend',
        explanation: 'Update inbox thread in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateInboxThread'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateInboxThread';
  }
  getSteps(): StepList<UpdateInboxThreadInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-inbox-thread group-label:"Resend"
// dex:explanation text:"Return the projected InboxThreadReference."
class ReturnUpdateInboxThread implements Step<MutationResult<InboxThreadReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxThreadReference>>();
  getStepType(): string {
    return 'ReturnUpdateInboxThread';
  }
  execute(_context: Context, result: MutationResult<InboxThreadReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
