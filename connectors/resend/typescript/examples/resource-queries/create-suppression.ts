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
  newCreateSuppressionStep,
  type Connection,
  type CreateSuppressionInput,
  exactIntegerJSONCodec,
  type SuppressionReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create suppression in Resend. */
export class CreateSuppressionFlow implements Flow<CreateSuppressionInput> {
  private readonly complete = new ReturnCreateSuppression();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateSuppressionStep<CreateSuppressionInput>({
      stepType: 'CreateSuppression',
      annotations: {
        groupId: 'create-suppression',
        groupLabel: 'Resend',
        explanation: 'Create suppression in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateSuppression'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateSuppression';
  }
  getSteps(): StepList<CreateSuppressionInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-suppression group-label:"Resend"
// dex:explanation text:"Return the projected SuppressionReference."
class ReturnCreateSuppression implements Step<MutationResult<SuppressionReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<SuppressionReference>>();
  getStepType(): string {
    return 'ReturnCreateSuppression';
  }
  execute(_context: Context, result: MutationResult<SuppressionReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
