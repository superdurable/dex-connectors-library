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
  newGetContactTopicsStep,
  type Connection,
  type GetContactTopicsInput,
  type ContactTopicPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get contact topics from Resend. */
export class GetContactTopicsFlow implements Flow<GetContactTopicsInput> {
  private readonly complete = new ReturnGetContactTopics();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetContactTopicsStep<GetContactTopicsInput>({
      stepType: 'GetContactTopics',
      annotations: {
        groupId: 'get-contact-topics',
        groupLabel: 'Resend',
        explanation: 'Get contact topics from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetContactTopics'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetContactTopics';
  }
  getSteps(): StepList<GetContactTopicsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-contact-topics group-label:"Resend"
// dex:explanation text:"Return the projected ContactTopicPage."
class ReturnGetContactTopics implements Step<QueryResult<ContactTopicPage>> {
  getStepType(): string {
    return 'ReturnGetContactTopics';
  }
  execute(_context: Context, result: QueryResult<ContactTopicPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
