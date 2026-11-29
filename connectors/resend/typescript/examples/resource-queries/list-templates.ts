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
  newListTemplatesStep,
  type Connection,
  type ListTemplatesInput,
  type TemplatePage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List templates from Resend. */
export class ListTemplatesFlow implements Flow<ListTemplatesInput> {
  private readonly complete = new ReturnListTemplates();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListTemplatesStep<ListTemplatesInput>({
      stepType: 'ListTemplates',
      annotations: {
        groupId: 'list-templates',
        groupLabel: 'Resend',
        explanation: 'List templates from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListTemplates'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListTemplates';
  }
  getSteps(): StepList<ListTemplatesInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-templates group-label:"Resend"
// dex:explanation text:"Return the projected TemplatePage."
class ReturnListTemplates implements Step<QueryResult<TemplatePage>> {
  getStepType(): string {
    return 'ReturnListTemplates';
  }
  execute(_context: Context, result: QueryResult<TemplatePage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
