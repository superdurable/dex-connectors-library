// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  jsonCodec,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListMeetingsStep,
  newGetMeetingStep,
  type Connection,
  type Operations,
  type GetMeetingInput,
  type MeetingPage,
  type MeetingActivity,
} from '@superdurable/connector-close';

interface MeetingPageSelection {
  leadId: string;
  skip?: number;
  limit?: number;
}

const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the first result when the page contains records."
class SelectMeeting implements Step<QueryResult<MeetingPage>> {
  readonly inputCodec = jsonCodec<QueryResult<MeetingPage>>();
  getStepType(): string {
    return 'SelectMeeting';
  }
  execute(_context: Context, result: QueryResult<MeetingPage>): StepDecision {
    const first = result.value.meetings?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetMeeting'), { meetingId: first.id });
  }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnMeeting implements Step<QueryResult<MeetingActivity>> {
  readonly inputCodec = jsonCodec<QueryResult<MeetingActivity>>();
  getStepType(): string {
    return 'ReturnMeeting';
  }
  execute(_context: Context, result: QueryResult<MeetingActivity>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first meeting on a selected page. */
export class MeetingInspectionFlow implements Flow<MeetingPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectMeeting();
  private readonly complete = new ReturnMeeting();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection<Pick<Operations, 'listMeetings' | 'getMeeting'>>) {
    this.page = newListMeetingsStep<MeetingPageSelection>({
      stepType: 'ListMeetings',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectMeeting'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Read the selected page of meetings.',
      },
    });
    this.detail = newGetMeetingStep<GetMeetingInput>({
      stepType: 'GetMeeting',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnMeeting'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Look up the selected meeting by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'CloseMeetingInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<MeetingPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
