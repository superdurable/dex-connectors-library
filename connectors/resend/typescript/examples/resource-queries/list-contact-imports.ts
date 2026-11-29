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
  newListContactImportsStep,
  type Connection,
  type ListContactImportsInput,
  exactIntegerJSONCodec,
  type ContactImportPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List contact imports from Resend. */
export class ListContactImportsFlow implements Flow<ListContactImportsInput> {
  private readonly complete = new ReturnListContactImports();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListContactImportsStep<ListContactImportsInput>({
      stepType: 'ListContactImports',
      annotations: {
        groupId: 'list-contact-imports',
        groupLabel: 'Resend',
        explanation: 'List contact imports from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListContactImports'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListContactImports';
  }
  getSteps(): StepList<ListContactImportsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-contact-imports group-label:"Resend"
// dex:explanation text:"Return the projected ContactImportPage."
class ReturnListContactImports implements Step<QueryResult<ContactImportPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ContactImportPage>>();
  getStepType(): string {
    return 'ReturnListContactImports';
  }
  execute(_context: Context, result: QueryResult<ContactImportPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
