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
  newGetContactPropertyStep,
  type Connection,
  type GetContactPropertyInput,
  type ContactProperty,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get contact property from Resend. */
export class GetContactPropertyFlow implements Flow<GetContactPropertyInput> {
  private readonly complete = new ReturnGetContactProperty();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetContactPropertyStep<GetContactPropertyInput>({
      stepType: 'GetContactProperty',
      annotations: {
        groupId: 'get-contact-property',
        groupLabel: 'Resend',
        explanation: 'Get contact property from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetContactProperty'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetContactProperty';
  }
  getSteps(): StepList<GetContactPropertyInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-contact-property group-label:"Resend"
// dex:explanation text:"Return the projected ContactProperty."
class ReturnGetContactProperty implements Step<QueryResult<ContactProperty>> {
  getStepType(): string {
    return 'ReturnGetContactProperty';
  }
  execute(_context: Context, result: QueryResult<ContactProperty>): StepDecision {
    return gracefulComplete(result.value);
  }
}
