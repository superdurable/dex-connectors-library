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
  newUpdateInboxAgentStep,
  type Connection,
  type UpdateInboxAgentInput,
  exactIntegerJSONCodec,
  type InboxAgentReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update inbox agent in Resend. */
export class UpdateInboxAgentFlow implements Flow<UpdateInboxAgentInput> {
  private readonly complete = new ReturnUpdateInboxAgent();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateInboxAgentStep<UpdateInboxAgentInput>({
      stepType: 'UpdateInboxAgent',
      annotations: {
        groupId: 'update-inbox-agent',
        groupLabel: 'Resend',
        explanation: 'Update inbox agent in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateInboxAgent'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateInboxAgent';
  }
  getSteps(): StepList<UpdateInboxAgentInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-inbox-agent group-label:"Resend"
// dex:explanation text:"Return the projected InboxAgentReference."
class ReturnUpdateInboxAgent implements Step<MutationResult<InboxAgentReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxAgentReference>>();
  getStepType(): string {
    return 'ReturnUpdateInboxAgent';
  }
  execute(_context: Context, result: MutationResult<InboxAgentReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
