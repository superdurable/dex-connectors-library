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
  newBatchAddSuppressionsStep,
  type Connection,
  type BatchAddSuppressionsInput,
  exactIntegerJSONCodec,
  type SuppressionBatch,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Batch add suppressions in Resend. */
export class BatchAddSuppressionsFlow implements Flow<BatchAddSuppressionsInput> {
  private readonly complete = new ReturnBatchAddSuppressions();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newBatchAddSuppressionsStep<BatchAddSuppressionsInput>({
      stepType: 'BatchAddSuppressions',
      annotations: {
        groupId: 'batch-add-suppressions',
        groupLabel: 'Resend',
        explanation: 'Batch add suppressions in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      added: new StepRef('ReturnBatchAddSuppressions'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendBatchAddSuppressions';
  }
  getSteps(): StepList<BatchAddSuppressionsInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:batch-add-suppressions group-label:"Resend"
// dex:explanation text:"Return the projected SuppressionBatch."
class ReturnBatchAddSuppressions implements Step<MutationResult<SuppressionBatch>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SuppressionBatch>>();
  getStepType(): string {
    return 'ReturnBatchAddSuppressions';
  }
  execute(_context: Context, result: MutationResult<SuppressionBatch>): StepDecision {
    return gracefulComplete(result.value);
  }
}
