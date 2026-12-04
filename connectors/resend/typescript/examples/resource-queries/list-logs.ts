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
  newListLogsStep,
  type Connection,
  type ListLogsInput,
  exactIntegerJSONCodec,
  type RequestLogPage,
} from '@superdurable/connector-resend';

/** Static Dex Web connection for this example. */
export const ConnectionName = 'resend';

/** List logs from Resend. */
export class ListLogsFlow implements Flow<ListLogsInput> {
  private readonly complete = new ReturnListLogs();
  private readonly read;
  constructor(connection: Connection) {
    this.read = newListLogsStep<ListLogsInput>({
      stepType: 'ListLogs',
      annotations: { groupId: 'list-logs', groupLabel: 'Resend', explanation: 'List logs from Resend.' },
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (input) => input,
      listed: new StepRef('ReturnListLogs'),
    });
  }
  getFlowType(): string {
    return 'TypeScriptResendListLogs';
  }
  getSteps(): StepList<ListLogsInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
}

// dex:group group-id:list-logs group-label:"Resend"
// dex:explanation text:"Return the projected RequestLogPage."
class ReturnListLogs implements Step<QueryResult<RequestLogPage>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<RequestLogPage>>();
  getStepType(): string {
    return 'ReturnListLogs';
  }
  execute(_context: Context, result: QueryResult<RequestLogPage>): StepDecision {
    return gracefulComplete(result.value);
  }
}
