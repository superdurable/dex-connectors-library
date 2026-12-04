// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { StepList, StepRef, goTo, gracefulComplete, type Context, type Flow, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { exactIntegerJSONCodec, newExportEventsStep, type Connection, type Operations, type ExportedEvents } from '@superdurable/connector-mixpanel';

/** Input for the Mixpanel event export Flow. */
export interface ExportRequest {
  /** Inclusive start date in YYYY-MM-DD format. */
  fromDate: string;
  /** Inclusive end date in YYYY-MM-DD format. */
  toDate: string;
  /** Number of events to return, between 1 and 100. */
  limit: number;
}

/** Run the event export with the named Mixpanel connection. */
export class ExportEventsFlow implements Flow<ExportRequest> {
  private readonly start = new PrepareRequest();
  private readonly complete = new CompleteQuery();
  private readonly query;

  /** Bind this query to the project's mixpanel connection. */
  constructor(connection: Connection<Pick<Operations, 'exportEvents'>>) {
    this.query = newExportEventsStep<ExportRequest>({
      stepType: 'ExportEventsInMixpanel',
      annotations: { groupId: 'event-export', groupLabel: 'Raw event export', explanation: 'Read a bounded date range of event identities.' },
      connection, connectionName: 'mixpanel', mapToOperationInput: request => request,
      exported: this.complete,
    });
  }

  /** Return the stable Flow identity. */
  getFlowType(): string { return 'MixpanelEventExport'; }

  /** Register the input, query, and completion Steps. */
  getSteps(): StepList<ExportRequest> {
    return StepList.startStep(this.start).otherSteps(this.query, this.complete);
  }
}

// dex:group group-id:event-export group-label:"Raw event export"
// dex:explanation text:"Forward the request to the configured Mixpanel query."
class PrepareRequest implements Step<ExportRequest> {
  getStepType(): string { return 'StartMixpanelEventExport'; }
  execute(_context: Context, input: ExportRequest): StepDecision {
    return goTo(new StepRef('ExportEventsInMixpanel'), input);
  }
}

// dex:group group-id:event-export group-label:"Raw event export"
// dex:explanation text:"Complete with the projected Mixpanel metadata."
class CompleteQuery implements Step<QueryResult<ExportedEvents>> {
  readonly inputCodec = exactIntegerJSONCodec<QueryResult<ExportedEvents>>();
  getStepType(): string { return 'CompleteMixpanelEventExport'; }
  execute(_context: Context, input: QueryResult<ExportedEvents>): StepDecision {
    return gracefulComplete(input.value);
  }
}
