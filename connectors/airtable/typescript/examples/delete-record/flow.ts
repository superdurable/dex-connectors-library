// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, gracefulComplete, type Context, type Flow, type Step } from '@superdurable/dex';
import type { MutationResult } from '@superdurable/connectors-sdk';
import { newDeleteRecordStep, type Connection, type DeletedRecord, type DeleteRecordInput } from '@superdurable/connector-airtable';

/** Named connection authorized for the selected table. */
export const ConnectionName = 'airtable-record-cleanup';

/** Delete the selected record and return its confirmed ID. */
export class DeleteRecordFlow implements Flow<DeleteRecordInput> {
  constructor(private readonly connection: Connection) {}
  getFlowType(): string { return 'TypeScriptAirtableDeleteRecord'; }
  getSteps(): StepList<DeleteRecordInput> {
    const finish = new FinishDeletion();
    return StepList.startStep(newDeleteRecordStep<DeleteRecordInput>({
      stepType: 'DeleteAirtableRecord',
      annotations: { groupId: 'airtable', groupLabel: 'Airtable', explanation: 'Delete the selected record.' },
      connection: this.connection, connectionName: ConnectionName,
      mapToOperationInput: request => request,
      deleted: finish,
    })).otherSteps(finish);
  }
  getPersistenceSchema() { return {}; }
}

// dex:group group-id:airtable group-label:"Airtable"
// dex:explanation text:"Return the record ID confirmed by Airtable."
class FinishDeletion implements Step<MutationResult<DeletedRecord>> {
  getStepType(): string { return 'FinishAirtableDeletion'; }
  execute(_context: Context, result: MutationResult<DeletedRecord>) { return gracefulComplete(result.value); }
}
