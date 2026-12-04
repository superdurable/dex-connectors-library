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
  newCreateInboxDraftStep,
  type Connection,
  type CreateInboxDraftInput,
  exactIntegerJSONCodec,
  type InboxDraftReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Create inbox draft in Resend. */
export class CreateInboxDraftFlow implements Flow<CreateInboxDraftInput> {
  private readonly complete = new ReturnCreateInboxDraft();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newCreateInboxDraftStep<CreateInboxDraftInput>({
      stepType: 'CreateInboxDraft',
      annotations: {
        groupId: 'create-inbox-draft',
        groupLabel: 'Resend',
        explanation: 'Create inbox draft in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      created: new StepRef('ReturnCreateInboxDraft'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendCreateInboxDraft';
  }
  getSteps(): StepList<CreateInboxDraftInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:create-inbox-draft group-label:"Resend"
// dex:explanation text:"Return the projected InboxDraftReference."
class ReturnCreateInboxDraft implements Step<MutationResult<InboxDraftReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxDraftReference>>();
  getStepType(): string {
    return 'ReturnCreateInboxDraft';
  }
  execute(_context: Context, result: MutationResult<InboxDraftReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
