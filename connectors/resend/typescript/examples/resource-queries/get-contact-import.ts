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
  newGetContactImportStep,
  type Connection,
  type GetContactImportInput,
  exactIntegerJSONCodec,
  type ContactImport,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** Get contact import from Resend. */
export class GetContactImportFlow implements Flow<GetContactImportInput> {
  private readonly complete = new ReturnGetContactImport();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newGetContactImportStep<GetContactImportInput>({
      stepType: 'GetContactImport',
      annotations: {
        groupId: 'get-contact-import',
        groupLabel: 'Resend',
        explanation: 'Get contact import from Resend.',
      },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      found: new StepRef('ReturnGetContactImport'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendGetContactImport';
  }
  getSteps(): StepList<GetContactImportInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:get-contact-import group-label:"Resend"
// dex:explanation text:"Return the projected ContactImport."
class ReturnGetContactImport implements Step<QueryResult<ContactImport>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ContactImport>>();
  getStepType(): string {
    return 'ReturnGetContactImport';
  }
  execute(_context: Context, result: QueryResult<ContactImport>): StepDecision {
    return gracefulComplete(result.value);
  }
}
