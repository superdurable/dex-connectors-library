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
  newBatchRemoveSuppressionsStep,
  type Connection,
  type BatchRemoveSuppressionsInput,
  exactIntegerJSONCodec,
  type RemovedSuppressionBatch,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Batch remove suppressions in Resend. */
export class BatchRemoveSuppressionsFlow implements Flow<BatchRemoveSuppressionsInput> {
  private readonly complete = new ReturnBatchRemoveSuppressions();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newBatchRemoveSuppressionsStep<BatchRemoveSuppressionsInput>({
      stepType: 'BatchRemoveSuppressions',
      annotations: {
        groupId: 'batch-remove-suppressions',
        groupLabel: 'Resend',
        explanation: 'Batch remove suppressions in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      removed: new StepRef('ReturnBatchRemoveSuppressions'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendBatchRemoveSuppressions';
  }
  getSteps(): StepList<BatchRemoveSuppressionsInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:batch-remove-suppressions group-label:"Resend"
// dex:explanation text:"Return the projected RemovedSuppressionBatch."
class ReturnBatchRemoveSuppressions implements Step<MutationResult<RemovedSuppressionBatch>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<RemovedSuppressionBatch>>();
  getStepType(): string {
    return 'ReturnBatchRemoveSuppressions';
  }
  execute(_context: Context, result: MutationResult<RemovedSuppressionBatch>): StepDecision {
    return gracefulComplete(result.value);
  }
}
