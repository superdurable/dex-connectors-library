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
  newCreateInboxStep,
  type Connection,
  type CreateInboxInput,
  exactIntegerJSONCodec,
  type InboxReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create inbox in Resend. */
export class CreateInboxFlow implements Flow<CreateInboxInput> {
  private readonly complete = new ReturnCreateInbox();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateInboxStep<CreateInboxInput>({
      stepType: 'CreateInbox',
      annotations: {
        groupId: 'create-inbox',
        groupLabel: 'Resend',
        explanation: 'Create inbox in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateInbox'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateInbox';
  }
  getSteps(): StepList<CreateInboxInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-inbox group-label:"Resend"
// dex:explanation text:"Return the projected InboxReference."
class ReturnCreateInbox implements Step<MutationResult<InboxReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxReference>>();
  getStepType(): string {
    return 'ReturnCreateInbox';
  }
  execute(_context: Context, result: MutationResult<InboxReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
