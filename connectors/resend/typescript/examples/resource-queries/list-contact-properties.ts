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
  newListContactPropertiesStep,
  type Connection,
  type ListContactPropertiesInput,
  type ContactPropertyPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List contact properties from Resend. */
export class ListContactPropertiesFlow implements Flow<ListContactPropertiesInput> {
  private readonly complete = new ReturnListContactProperties();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListContactPropertiesStep<ListContactPropertiesInput>({
      stepType: 'ListContactProperties',
      annotations: {
        groupId: 'list-contact-properties',
        groupLabel: 'Resend',
        explanation: 'List contact properties from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListContactProperties'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListContactProperties';
  }
  getSteps(): StepList<ListContactPropertiesInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-contact-properties group-label:"Resend"
// dex:explanation text:"Return the projected ContactPropertyPage."
class ReturnListContactProperties implements Step<QueryResult<ContactPropertyPage>> {
  getStepType(): string {
    return 'ReturnListContactProperties';
  }
  execute(_context: Context, result: QueryResult<ContactPropertyPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
