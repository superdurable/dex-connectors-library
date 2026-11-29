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
  newDeleteInboxThreadStep,
  type Connection,
  type DeleteInboxThreadInput,
  exactIntegerJSONCodec,
  type DeletedInboxThread,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete inbox thread in Resend. */
export class DeleteInboxThreadFlow implements Flow<DeleteInboxThreadInput> {
  private readonly complete = new ReturnDeleteInboxThread();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteInboxThreadStep<DeleteInboxThreadInput>({
      stepType: 'DeleteInboxThread',
      annotations: {
        groupId: 'delete-inbox-thread',
        groupLabel: 'Resend',
        explanation: 'Delete inbox thread in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteInboxThread'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteInboxThread';
  }
  getSteps(): StepList<DeleteInboxThreadInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-inbox-thread group-label:"Resend"
// dex:explanation text:"Return the projected DeletedInboxThread."
class ReturnDeleteInboxThread implements Step<MutationResult<DeletedInboxThread>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedInboxThread>>();
  getStepType(): string {
    return 'ReturnDeleteInboxThread';
  }
  execute(_context: Context, result: MutationResult<DeletedInboxThread>): StepDecision {
    return gracefulComplete(result.value);
  }
}
