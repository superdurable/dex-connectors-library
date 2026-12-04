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
  newDeleteInboxDraftStep,
  type Connection,
  type DeleteInboxDraftInput,
  exactIntegerJSONCodec,
  type DeletedInboxDraft,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete inbox draft in Resend. */
export class DeleteInboxDraftFlow implements Flow<DeleteInboxDraftInput> {
  private readonly complete = new ReturnDeleteInboxDraft();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteInboxDraftStep<DeleteInboxDraftInput>({
      stepType: 'DeleteInboxDraft',
      annotations: {
        groupId: 'delete-inbox-draft',
        groupLabel: 'Resend',
        explanation: 'Delete inbox draft in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteInboxDraft'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteInboxDraft';
  }
  getSteps(): StepList<DeleteInboxDraftInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-inbox-draft group-label:"Resend"
// dex:explanation text:"Return the projected DeletedInboxDraft."
class ReturnDeleteInboxDraft implements Step<MutationResult<DeletedInboxDraft>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedInboxDraft>>();
  getStepType(): string {
    return 'ReturnDeleteInboxDraft';
  }
  execute(_context: Context, result: MutationResult<DeletedInboxDraft>): StepDecision {
    return gracefulComplete(result.value);
  }
}
