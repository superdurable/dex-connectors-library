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
  DuplicateTemplateDefinition,
  newDuplicateTemplateStep,
  type Connection,
  type DuplicateTemplateInput,
  exactIntegerJSONCodec,
  type TemplateReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Duplicate template in Resend. */
export class DuplicateTemplateFlow implements Flow<DuplicateTemplateInput> {
  private readonly complete = new ReturnDuplicateTemplate();
  private readonly action;
  constructor(connection: Connection, maxSends = DuplicateTemplateDefinition.maxSends!) {
    this.action = newDuplicateTemplateStep<DuplicateTemplateInput>({
      stepType: 'DuplicateTemplate',
      annotations: {
        groupId: 'duplicate-template',
        groupLabel: 'Resend',
        explanation: 'Duplicate template in Resend.',
      },
      connection,
      maxSends: maxSends,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      duplicated: new StepRef('ReturnDuplicateTemplate'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDuplicateTemplate';
  }
  getSteps(): StepList<DuplicateTemplateInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:duplicate-template group-label:"Resend"
// dex:explanation text:"Return the projected TemplateReference."
class ReturnDuplicateTemplate implements Step<MutationResult<TemplateReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TemplateReference>>();
  getStepType(): string {
    return 'ReturnDuplicateTemplate';
  }
  execute(_context: Context, result: MutationResult<TemplateReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
