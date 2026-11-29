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
  newPublishTemplateStep,
  type Connection,
  type PublishTemplateInput,
  exactIntegerJSONCodec,
  type TemplateReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Publish template in Resend. */
export class PublishTemplateFlow implements Flow<PublishTemplateInput> {
  private readonly complete = new ReturnPublishTemplate();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newPublishTemplateStep<PublishTemplateInput>({
      stepType: 'PublishTemplate',
      annotations: {
        groupId: 'publish-template',
        groupLabel: 'Resend',
        explanation: 'Publish template in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      published: new StepRef('ReturnPublishTemplate'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendPublishTemplate';
  }
  getSteps(): StepList<PublishTemplateInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:publish-template group-label:"Resend"
// dex:explanation text:"Return the projected TemplateReference."
class ReturnPublishTemplate implements Step<MutationResult<TemplateReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TemplateReference>>();
  getStepType(): string {
    return 'ReturnPublishTemplate';
  }
  execute(_context: Context, result: MutationResult<TemplateReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
