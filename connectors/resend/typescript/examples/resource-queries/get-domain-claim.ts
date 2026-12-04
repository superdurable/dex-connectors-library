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
  newGetDomainClaimStep,
  type Connection,
  type GetDomainClaimInput,
  type DomainClaim,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get domain claim from Resend. */
export class GetDomainClaimFlow implements Flow<GetDomainClaimInput> {
  private readonly complete = new ReturnGetDomainClaim();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetDomainClaimStep<GetDomainClaimInput>({
      stepType: 'GetDomainClaim',
      annotations: {
        groupId: 'get-domain-claim',
        groupLabel: 'Resend',
        explanation: 'Get domain claim from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetDomainClaim'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetDomainClaim';
  }
  getSteps(): StepList<GetDomainClaimInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-domain-claim group-label:"Resend"
// dex:explanation text:"Return the projected DomainClaim."
class ReturnGetDomainClaim implements Step<QueryResult<DomainClaim>> {
  getStepType(): string {
    return 'ReturnGetDomainClaim';
  }
  execute(_context: Context, result: QueryResult<DomainClaim>): StepDecision {
    return gracefulComplete(result.value);
  }
}
