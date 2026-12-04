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
  newUpdateTopicStep,
  type Connection,
  type UpdateTopicInput,
  exactIntegerJSONCodec,
  type TopicReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update topic in Resend. */
export class UpdateTopicFlow implements Flow<UpdateTopicInput> {
  private readonly complete = new ReturnUpdateTopic();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateTopicStep<UpdateTopicInput>({
      stepType: 'UpdateTopic',
      annotations: {
        groupId: 'update-topic',
        groupLabel: 'Resend',
        explanation: 'Update topic in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateTopic'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateTopic';
  }
  getSteps(): StepList<UpdateTopicInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-topic group-label:"Resend"
// dex:explanation text:"Return the projected TopicReference."
class ReturnUpdateTopic implements Step<MutationResult<TopicReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TopicReference>>();
  getStepType(): string {
    return 'ReturnUpdateTopic';
  }
  execute(_context: Context, result: MutationResult<TopicReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
