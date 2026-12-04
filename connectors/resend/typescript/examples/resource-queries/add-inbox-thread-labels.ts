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
  newAddInboxThreadLabelsStep,
  type Connection,
  type ChangeInboxThreadLabelsInput,
  exactIntegerJSONCodec,
  type InboxThreadLabelList,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Add inbox thread labels in Resend. */
export class AddInboxThreadLabelsFlow implements Flow<ChangeInboxThreadLabelsInput> {
  private readonly complete = new ReturnAddInboxThreadLabels();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newAddInboxThreadLabelsStep<ChangeInboxThreadLabelsInput>({
      stepType: 'AddInboxThreadLabels',
      annotations: {
        groupId: 'add-inbox-thread-labels',
        groupLabel: 'Resend',
        explanation: 'Add inbox thread labels in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnAddInboxThreadLabels'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendAddInboxThreadLabels';
  }
  getSteps(): StepList<ChangeInboxThreadLabelsInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:add-inbox-thread-labels group-label:"Resend"
// dex:explanation text:"Return the projected InboxThreadLabelList."
class ReturnAddInboxThreadLabels implements Step<MutationResult<InboxThreadLabelList>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxThreadLabelList>>();
  getStepType(): string {
    return 'ReturnAddInboxThreadLabels';
  }
  execute(_context: Context, result: MutationResult<InboxThreadLabelList>): StepDecision {
    return gracefulComplete(result.value);
  }
}
