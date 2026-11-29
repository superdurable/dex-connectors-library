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
  newGetTemplateStep,
  type Connection,
  type GetTemplateInput,
  type Template,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get template from Resend. */
export class GetTemplateFlow implements Flow<GetTemplateInput> {
  private readonly complete = new ReturnGetTemplate();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetTemplateStep<GetTemplateInput>({
      stepType: 'GetTemplate',
      annotations: {
        groupId: 'get-template',
        groupLabel: 'Resend',
        explanation: 'Get template from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetTemplate'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetTemplate';
  }
  getSteps(): StepList<GetTemplateInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-template group-label:"Resend"
// dex:explanation text:"Return the projected Template."
class ReturnGetTemplate implements Step<QueryResult<Template>> {
  getStepType(): string {
    return 'ReturnGetTemplate';
  }
  execute(_context: Context, result: QueryResult<Template>): StepDecision {
    return gracefulComplete(result.value);
  }
}
