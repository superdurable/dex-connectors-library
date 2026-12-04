// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { newRunRealtimeReportStep, type Connection, type RunRealtimeReportInput, type ReportPage } from '@superdurable/connector-google-analytics';

/** Static Dex Web connection for the Analytics 4 example. */
export const ConnectionName = 'google-analytics-4';
const resultAttribute = new Attribute<ReportPage>('google-analytics-4-realtime-report', jsonCodec<ReportPage>());

/** Read a realtime report for a GA4 property. */
export class RealtimeReportFlow implements Flow<RunRealtimeReportInput> {
  private readonly complete = new CompleteRealtimeReport();
  private readonly read;
  /** Bind the required static connection. */ constructor(connection: Connection) {
    if (connection.reference.name !== ConnectionName) throw new TypeError('Analytics 4 connection name differs');
    this.read = newRunRealtimeReportStep<RunRealtimeReportInput>({
      stepType: 'CallRunRealtimeReport',
      annotations: { groupId: 'provider', groupLabel: 'Analytics 4', explanation: 'Read a realtime report using Google OAuth.' },
      connection, connectionName: ConnectionName,
      mapToOperationInput: input => input, reported: this.complete,
    });
  }
  /** Stable Flow identity. */ getFlowType(): string { return 'GoogleAnalytics4RealtimeReportTypeScript'; }
  /** Register the provider and completion Steps. */ getSteps(): StepList<RunRealtimeReportInput> {
    return StepList.startStep(this.read).otherSteps(this.complete);
  }
  /** Register the persisted provider result. */ getPersistenceSchema(): PersistenceSchema { return { attributes: [resultAttribute] }; }
}

// dex:group group-id:result group-label:"Result"
// dex:explanation text:"Persist the page and complete the Flow."
class CompleteRealtimeReport implements Step<QueryResult<ReportPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ReportPage>>();
  getStepType(): string { return 'CompleteRealtimeReport'; }
  execute(context: Context, result: QueryResult<ReportPage>): StepDecision {
    resultAttribute.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
