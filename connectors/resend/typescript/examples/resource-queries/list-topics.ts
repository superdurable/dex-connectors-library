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
  newListTopicsStep,
  type Connection,
  type ListTopicsInput,
  type TopicPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List topics from Resend. */
export class ListTopicsFlow implements Flow<ListTopicsInput> {
  private readonly complete = new ReturnListTopics();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListTopicsStep<ListTopicsInput>({
      stepType: 'ListTopics',
      annotations: { groupId: 'list-topics', groupLabel: 'Resend', explanation: 'List topics from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListTopics'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListTopics';
  }
  getSteps(): StepList<ListTopicsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-topics group-label:"Resend"
// dex:explanation text:"Return the projected TopicPage."
class ReturnListTopics implements Step<QueryResult<TopicPage>> {
  getStepType(): string {
    return 'ReturnListTopics';
  }
  execute(_context: Context, result: QueryResult<TopicPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
