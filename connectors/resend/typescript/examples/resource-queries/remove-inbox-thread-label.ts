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
  newRemoveInboxThreadLabelStep,
  type Connection,
  type RemoveInboxThreadLabelInput,
  exactIntegerJSONCodec,
  type InboxThreadLabelList,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Remove inbox thread label in Resend. */
export class RemoveInboxThreadLabelFlow implements Flow<RemoveInboxThreadLabelInput> {
  private readonly complete = new ReturnRemoveInboxThreadLabel();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newRemoveInboxThreadLabelStep<RemoveInboxThreadLabelInput>({
      stepType: 'RemoveInboxThreadLabel',
      annotations: {
        groupId: 'remove-inbox-thread-label',
        groupLabel: 'Resend',
        explanation: 'Remove inbox thread label in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnRemoveInboxThreadLabel'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendRemoveInboxThreadLabel';
  }
  getSteps(): StepList<RemoveInboxThreadLabelInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:remove-inbox-thread-label group-label:"Resend"
// dex:explanation text:"Return the projected InboxThreadLabelList."
class ReturnRemoveInboxThreadLabel implements Step<MutationResult<InboxThreadLabelList>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxThreadLabelList>>();
  getStepType(): string {
    return 'ReturnRemoveInboxThreadLabel';
  }
  execute(_context: Context, result: MutationResult<InboxThreadLabelList>): StepDecision {
    return gracefulComplete(result.value);
  }
}
