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
  newUpdateContactTopicsStep,
  type Connection,
  type UpdateContactTopicsInput,
  exactIntegerJSONCodec,
  type UpdatedContactTopics,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update contact topics in Resend. */
export class UpdateContactTopicsFlow implements Flow<UpdateContactTopicsInput> {
  private readonly complete = new ReturnUpdateContactTopics();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateContactTopicsStep<UpdateContactTopicsInput>({
      stepType: 'UpdateContactTopics',
      annotations: {
        groupId: 'update-contact-topics',
        groupLabel: 'Resend',
        explanation: 'Update contact topics in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateContactTopics'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateContactTopics';
  }
  getSteps(): StepList<UpdateContactTopicsInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-contact-topics group-label:"Resend"
// dex:explanation text:"Return the projected UpdatedContactTopics."
class ReturnUpdateContactTopics implements Step<MutationResult<UpdatedContactTopics>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<UpdatedContactTopics>>();
  getStepType(): string {
    return 'ReturnUpdateContactTopics';
  }
  execute(_context: Context, result: MutationResult<UpdatedContactTopics>): StepDecision {
    return gracefulComplete(result.value);
  }
}
