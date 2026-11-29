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
  newGetInboxAgentStep,
  type Connection,
  type GetInboxAgentInput,
  type InboxAgentSettings,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get inbox agent from Resend. */
export class GetInboxAgentFlow implements Flow<GetInboxAgentInput> {
  private readonly complete = new ReturnGetInboxAgent();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetInboxAgentStep<GetInboxAgentInput>({
      stepType: 'GetInboxAgent',
      annotations: {
        groupId: 'get-inbox-agent',
        groupLabel: 'Resend',
        explanation: 'Get inbox agent from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetInboxAgent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetInboxAgent';
  }
  getSteps(): StepList<GetInboxAgentInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-inbox-agent group-label:"Resend"
// dex:explanation text:"Return the projected InboxAgentSettings."
class ReturnGetInboxAgent implements Step<QueryResult<InboxAgentSettings>> {
  getStepType(): string {
    return 'ReturnGetInboxAgent';
  }
  execute(_context: Context, result: QueryResult<InboxAgentSettings>): StepDecision {
    return gracefulComplete(result.value);
  }
}
