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
  newListDealNotesStep,
  newGetDealNoteStep,
  type Connection,
  type GetDealNoteInput,
  type DealNotesPage,
  type DealNoteMetadata,
} from '@superdurable/connector-activecampaign';

interface DealNotePageSelection {
  dealId: string;
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectDealNote implements Step<QueryResult<DealNotesPage>> {
  readonly inputCodec = jsonCodec<QueryResult<DealNotesPage>>();
  getStepType(): string {
    return 'SelectDealNote';
  }
  execute(_context: Context, result: QueryResult<DealNotesPage>): StepDecision {
    const first = result.value.notes?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetDealNote'), { noteId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnDealNote implements Step<QueryResult<DealNoteMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<DealNoteMetadata>>();
  getStepType(): string {
    return 'ReturnDealNote';
  }
  execute(_context: Context, result: QueryResult<DealNoteMetadata>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first note on a selected page. */
export class DealNoteInspectionFlow implements Flow<DealNotePageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectDealNote();
  private readonly complete = new ReturnDealNote();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListDealNotesStep<DealNotePageSelection>({
      stepType: 'ListDealNotes',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectDealNote'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of notes.',
      },
    });
    this.detail = newGetDealNoteStep<GetDealNoteInput>({
      stepType: 'GetDealNote',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnDealNote'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected note by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignDealNoteInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<DealNotePageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
