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
  newDeleteDomainStep,
  type Connection,
  type DeleteDomainInput,
  exactIntegerJSONCodec,
  type DeletedDomain,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Delete domain in Resend. */
export class DeleteDomainFlow implements Flow<DeleteDomainInput> {
  private readonly complete = new ReturnDeleteDomain();
  private readonly deletion;
  constructor(connection: Connection) {
    this.deletion = newDeleteDomainStep<DeleteDomainInput>({
      stepType: 'DeleteDomain',
      annotations: {
        groupId: 'delete-domain',
        groupLabel: 'Resend',
        explanation: 'Delete domain in Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      deleted: new StepRef('ReturnDeleteDomain'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendDeleteDomain';
  }
  getSteps(): StepList<DeleteDomainInput> {
    return StepList.startStep(this.deletion).otherSteps(this.complete);
  }
}

// dex:group group-id:delete-domain group-label:"Resend"
// dex:explanation text:"Return the projected DeletedDomain."
class ReturnDeleteDomain implements Step<MutationResult<DeletedDomain>> {
  readonly inputCodec = exactIntegerJSONCodec<MutationResult<DeletedDomain>>();
  getStepType(): string {
    return 'ReturnDeleteDomain';
  }
  execute(_context: Context, result: MutationResult<DeletedDomain>): StepDecision {
    return gracefulComplete(result.value);
  }
}
