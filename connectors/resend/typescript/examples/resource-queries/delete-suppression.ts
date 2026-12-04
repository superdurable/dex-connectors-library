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
  newDeleteSuppressionStep,
  type Connection,
  type DeleteSuppressionInput,
  exactIntegerJSONCodec,
  type DeletedSuppression,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete suppression in Resend. */
export class DeleteSuppressionFlow implements Flow<DeleteSuppressionInput> {
  private readonly complete = new ReturnDeleteSuppression();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteSuppressionStep<DeleteSuppressionInput>({
      stepType: 'DeleteSuppression',
      annotations: {
        groupId: 'delete-suppression',
        groupLabel: 'Resend',
        explanation: 'Delete suppression in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteSuppression'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteSuppression';
  }
  getSteps(): StepList<DeleteSuppressionInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-suppression group-label:"Resend"
// dex:explanation text:"Return the projected DeletedSuppression."
class ReturnDeleteSuppression implements Step<MutationResult<DeletedSuppression>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedSuppression>>();
  getStepType(): string {
    return 'ReturnDeleteSuppression';
  }
  execute(_context: Context, result: MutationResult<DeletedSuppression>): StepDecision {
    return gracefulComplete(result.value);
  }
}
