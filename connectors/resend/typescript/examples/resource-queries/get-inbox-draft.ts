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
  newGetInboxDraftStep,
  type Connection,
  type GetInboxDraftInput,
  exactIntegerJSONCodec,
  type InboxDraft,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get inbox draft from Resend. */
export class GetInboxDraftFlow implements Flow<GetInboxDraftInput> {
  private readonly complete = new ReturnGetInboxDraft();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetInboxDraftStep<GetInboxDraftInput>({
      stepType: 'GetInboxDraft',
      annotations: {
        groupId: 'get-inbox-draft',
        groupLabel: 'Resend',
        explanation: 'Get inbox draft from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetInboxDraft'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetInboxDraft';
  }
  getSteps(): StepList<GetInboxDraftInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-inbox-draft group-label:"Resend"
// dex:explanation text:"Return the projected InboxDraft."
class ReturnGetInboxDraft implements Step<QueryResult<InboxDraft>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<InboxDraft>>();
  getStepType(): string {
    return 'ReturnGetInboxDraft';
  }
  execute(_context: Context, result: QueryResult<InboxDraft>): StepDecision {
    return gracefulComplete(result.value);
  }
}
