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
  newUpdateTemplateStep,
  type Connection,
  type UpdateTemplateInput,
  exactIntegerJSONCodec,
  type TemplateReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update template in Resend. */
export class UpdateTemplateFlow implements Flow<UpdateTemplateInput> {
  private readonly complete = new ReturnUpdateTemplate();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateTemplateStep<UpdateTemplateInput>({
      stepType: 'UpdateTemplate',
      annotations: {
        groupId: 'update-template',
        groupLabel: 'Resend',
        explanation: 'Update template in Resend.',
      },
      inputCodec: exactIntegerJSONCodec<UpdateTemplateInput>(),
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateTemplate'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateTemplate';
  }
  getSteps(): StepList<UpdateTemplateInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-template group-label:"Resend"
// dex:explanation text:"Return the projected TemplateReference."
class ReturnUpdateTemplate implements Step<MutationResult<TemplateReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TemplateReference>>();
  getStepType(): string {
    return 'ReturnUpdateTemplate';
  }
  execute(_context: Context, result: MutationResult<TemplateReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
