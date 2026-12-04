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
  newSetInboxThreadLabelsStep,
  type Connection,
  type ChangeInboxThreadLabelsInput,
  exactIntegerJSONCodec,
  type InboxThreadLabelList,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Set inbox thread labels in Resend. */
export class SetInboxThreadLabelsFlow implements Flow<ChangeInboxThreadLabelsInput> {
  private readonly complete = new ReturnSetInboxThreadLabels();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newSetInboxThreadLabelsStep<ChangeInboxThreadLabelsInput>({
      stepType: 'SetInboxThreadLabels',
      annotations: {
        groupId: 'set-inbox-thread-labels',
        groupLabel: 'Resend',
        explanation: 'Set inbox thread labels in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnSetInboxThreadLabels'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendSetInboxThreadLabels';
  }
  getSteps(): StepList<ChangeInboxThreadLabelsInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:set-inbox-thread-labels group-label:"Resend"
// dex:explanation text:"Return the projected InboxThreadLabelList."
class ReturnSetInboxThreadLabels implements Step<MutationResult<InboxThreadLabelList>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxThreadLabelList>>();
  getStepType(): string {
    return 'ReturnSetInboxThreadLabels';
  }
  execute(_context: Context, result: MutationResult<InboxThreadLabelList>): StepDecision {
    return gracefulComplete(result.value);
  }
}
