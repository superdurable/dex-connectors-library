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
  newCreateTemplateStep,
  type Connection,
  type CreateTemplateInput,
  exactIntegerJSONCodec,
  type TemplateReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create template in Resend. */
export class CreateTemplateFlow implements Flow<CreateTemplateInput> {
  private readonly complete = new ReturnCreateTemplate();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateTemplateStep<CreateTemplateInput>({
      stepType: 'CreateTemplate',
      annotations: {
        groupId: 'create-template',
        groupLabel: 'Resend',
        explanation: 'Create template in Resend.',
      },
      connection,
      inputCodec: exactIntegerJSONCodec<CreateTemplateInput>(),
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateTemplate'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateTemplate';
  }
  getSteps(): StepList<CreateTemplateInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-template group-label:"Resend"
// dex:explanation text:"Return the projected TemplateReference."
class ReturnCreateTemplate implements Step<MutationResult<TemplateReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TemplateReference>>();
  getStepType(): string {
    return 'ReturnCreateTemplate';
  }
  execute(_context: Context, result: MutationResult<TemplateReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
