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
  newListDomainsStep,
  type Connection,
  type ListDomainsInput,
  type DomainPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List domains from Resend. */
export class ListDomainsFlow implements Flow<ListDomainsInput> {
  private readonly complete = new ReturnListDomains();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListDomainsStep<ListDomainsInput>({
      stepType: 'ListDomains',
      annotations: {
        groupId: 'list-domains',
        groupLabel: 'Resend',
        explanation: 'List domains from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListDomains'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListDomains';
  }
  getSteps(): StepList<ListDomainsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-domains group-label:"Resend"
// dex:explanation text:"Return the projected DomainPage."
class ReturnListDomains implements Step<QueryResult<DomainPage>> {
  getStepType(): string {
    return 'ReturnListDomains';
  }
  execute(_context: Context, result: QueryResult<DomainPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
