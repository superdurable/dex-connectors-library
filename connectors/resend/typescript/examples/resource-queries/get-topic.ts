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
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newGetTopicStep,
  type Connection,
  type GetTopicInput,
  type Topic,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get topic from Resend. */
export class GetTopicFlow implements Flow<GetTopicInput> {
  private readonly complete = new ReturnGetTopic();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetTopicStep<GetTopicInput>({
      stepType: 'GetTopic',
      annotations: { groupId: 'get-topic', groupLabel: 'Resend', explanation: 'Get topic from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetTopic'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetTopic';
  }
  getSteps(): StepList<GetTopicInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-topic group-label:"Resend"
// dex:explanation text:"Return the projected Topic."
class ReturnGetTopic implements Step<QueryResult<Topic>> {
  getStepType(): string {
    return 'ReturnGetTopic';
  }
  execute(_context: Context, result: QueryResult<Topic>): StepDecision {
    return gracefulComplete(result.value);
  }
}
