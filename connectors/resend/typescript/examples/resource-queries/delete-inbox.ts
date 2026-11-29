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
  newDeleteInboxStep,
  type Connection,
  type DeleteInboxInput,
  exactIntegerJSONCodec,
  type DeletedInbox,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete inbox in Resend. */
export class DeleteInboxFlow implements Flow<DeleteInboxInput> {
  private readonly complete = new ReturnDeleteInbox();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteInboxStep<DeleteInboxInput>({
      stepType: 'DeleteInbox',
      annotations: { groupId: 'delete-inbox', groupLabel: 'Resend', explanation: 'Delete inbox in Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteInbox'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteInbox';
  }
  getSteps(): StepList<DeleteInboxInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-inbox group-label:"Resend"
// dex:explanation text:"Return the projected DeletedInbox."
class ReturnDeleteInbox implements Step<MutationResult<DeletedInbox>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedInbox>>();
  getStepType(): string {
    return 'ReturnDeleteInbox';
  }
  execute(_context: Context, result: MutationResult<DeletedInbox>): StepDecision {
    return gracefulComplete(result.value);
  }
}
