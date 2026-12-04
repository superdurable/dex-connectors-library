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
  newDeleteTopicStep,
  type Connection,
  type DeleteTopicInput,
  exactIntegerJSONCodec,
  type DeletedTopic,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete topic in Resend. */
export class DeleteTopicFlow implements Flow<DeleteTopicInput> {
  private readonly complete = new ReturnDeleteTopic();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteTopicStep<DeleteTopicInput>({
      stepType: 'DeleteTopic',
      annotations: { groupId: 'delete-topic', groupLabel: 'Resend', explanation: 'Delete topic in Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteTopic'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteTopic';
  }
  getSteps(): StepList<DeleteTopicInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-topic group-label:"Resend"
// dex:explanation text:"Return the projected DeletedTopic."
class ReturnDeleteTopic implements Step<MutationResult<DeletedTopic>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedTopic>>();
  getStepType(): string {
    return 'ReturnDeleteTopic';
  }
  execute(_context: Context, result: MutationResult<DeletedTopic>): StepDecision {
    return gracefulComplete(result.value);
  }
}
