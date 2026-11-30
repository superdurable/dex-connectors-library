// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import { newCreateRecordStep, type Connection, type Record, type CreateRecordInput } from '@superdurable/connector-airtable';

/** Named connection authorized for the selected table. */
export const ConnectionName = 'airtable-record-intake';

/** Create the requested record and return its confirmed ID. */
export class CreateRecordFlow implements Flow<CreateRecordInput> {
  constructor(private readonly connection: Connection) {}
  getFlowType(): string { return 'TypeScriptAirtableCreateRecord'; }
  getSteps(): StepList<CreateRecordInput> {
    const finish = new FinishCreation();
    return StepList.startStep(newCreateRecordStep<CreateRecordInput>({
      stepType: 'CreateAirtableRecord',
      annotations: { groupId: 'airtable', groupLabel: 'Airtable', explanation: 'Create the requested record.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => request,
      created: finish,
    })).otherSteps(finish);
  }
  getPersistenceSchema() { return {}; }
}

// dex:group group-id:airtable group-label:"Airtable"
// dex:explanation text:"Return the record ID confirmed by Airtable."
class FinishCreation implements Step<MutationResult<Record>> {
  getStepType(): string { return 'FinishAirtableCreation'; }
  execute(_context: Context, result: MutationResult<Record>) { return gracefulComplete(result.value); }
}
