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
  newGetDomainStep,
  type Connection,
  type GetDomainInput,
  type Domain,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get domain from Resend. */
export class GetDomainFlow implements Flow<GetDomainInput> {
  private readonly complete = new ReturnGetDomain();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetDomainStep<GetDomainInput>({
      stepType: 'GetDomain',
      annotations: { groupId: 'get-domain', groupLabel: 'Resend', explanation: 'Get domain from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetDomain'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetDomain';
  }
  getSteps(): StepList<GetDomainInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-domain group-label:"Resend"
// dex:explanation text:"Return the projected Domain."
class ReturnGetDomain implements Step<QueryResult<Domain>> {
  getStepType(): string {
    return 'ReturnGetDomain';
  }
  execute(_context: Context, result: QueryResult<Domain>): StepDecision {
    return gracefulComplete(result.value);
  }
}
