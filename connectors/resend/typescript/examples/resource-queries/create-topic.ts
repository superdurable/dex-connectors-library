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
  newCreateTopicStep,
  type Connection,
  type CreateTopicInput,
  exactIntegerJSONCodec,
  type TopicReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create topic in Resend. */
export class CreateTopicFlow implements Flow<CreateTopicInput> {
  private readonly complete = new ReturnCreateTopic();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateTopicStep<CreateTopicInput>({
      stepType: 'CreateTopic',
      annotations: {
        groupId: 'create-topic',
        groupLabel: 'Resend',
        explanation: 'Create topic in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateTopic'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateTopic';
  }
  getSteps(): StepList<CreateTopicInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-topic group-label:"Resend"
// dex:explanation text:"Return the projected TopicReference."
class ReturnCreateTopic implements Step<MutationResult<TopicReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<TopicReference>>();
  getStepType(): string {
    return 'ReturnCreateTopic';
  }
  execute(_context: Context, result: MutationResult<TopicReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
