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
  newUpdateInboxDraftStep,
  type Connection,
  type UpdateInboxDraftInput,
  exactIntegerJSONCodec,
  type InboxDraftReference,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Update inbox draft in Resend. */
export class UpdateInboxDraftFlow implements Flow<UpdateInboxDraftInput> {
  private readonly complete = new ReturnUpdateInboxDraft();
  private readonly action;
  constructor(connection: Connection) {
    this.action = newUpdateInboxDraftStep<UpdateInboxDraftInput>({
      stepType: 'UpdateInboxDraft',
      annotations: {
        groupId: 'update-inbox-draft',
        groupLabel: 'Resend',
        explanation: 'Update inbox draft in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      updated: new StepRef('ReturnUpdateInboxDraft'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendUpdateInboxDraft';
  }
  getSteps(): StepList<UpdateInboxDraftInput> {
    return StepList.startStep(this.action).otherSteps(this.complete);
  }
}

// dex:group group-id:update-inbox-draft group-label:"Resend"
// dex:explanation text:"Return the projected InboxDraftReference."
class ReturnUpdateInboxDraft implements Step<MutationResult<InboxDraftReference>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<InboxDraftReference>>();
  getStepType(): string {
    return 'ReturnUpdateInboxDraft';
  }
  execute(_context: Context, result: MutationResult<InboxDraftReference>): StepDecision {
    return gracefulComplete(result.value);
  }
}
