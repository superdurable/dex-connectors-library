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
  newUpdateInboxStep,
  type Connection,
  type UpdateInboxInput,
  exactIntegerJSONCodec,
  type InboxReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update inbox in Resend. */
export class UpdateInboxFlow implements Flow<UpdateInboxInput> {
  private readonly complete = new ReturnUpdateInbox();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateInboxStep<UpdateInboxInput>({
      stepType: 'UpdateInbox',
      annotations: {
        groupId: 'update-inbox',
        groupLabel: 'Resend',
        explanation: 'Update inbox in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateInbox'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateInbox';
  }
  getSteps(): StepList<UpdateInboxInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-inbox group-label:"Resend"
// dex:explanation text:"Return the projected InboxReference."
class ReturnUpdateInbox implements Step<MutationResult<InboxReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxReference>>();
  getStepType(): string {
    return 'ReturnUpdateInbox';
  }
  execute(_context: Context, result: MutationResult<InboxReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
