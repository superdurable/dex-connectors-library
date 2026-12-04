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
  newDeleteTemplateStep,
  type Connection,
  type DeleteTemplateInput,
  exactIntegerJSONCodec,
  type DeletedTemplate,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete template in Resend. */
export class DeleteTemplateFlow implements Flow<DeleteTemplateInput> {
  private readonly complete = new ReturnDeleteTemplate();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteTemplateStep<DeleteTemplateInput>({
      stepType: 'DeleteTemplate',
      annotations: {
        groupId: 'delete-template',
        groupLabel: 'Resend',
        explanation: 'Delete template in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteTemplate'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteTemplate';
  }
  getSteps(): StepList<DeleteTemplateInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-template group-label:"Resend"
// dex:explanation text:"Return the projected DeletedTemplate."
class ReturnDeleteTemplate implements Step<MutationResult<DeletedTemplate>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedTemplate>>();
  getStepType(): string {
    return 'ReturnDeleteTemplate';
  }
  execute(_context: Context, result: MutationResult<DeletedTemplate>): StepDecision {
    return gracefulComplete(result.value);
  }
}
