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
  newListNotesStep,
  newGetNoteStep,
  type Connection,
  type Operations,
  type GetNoteInput,
  type NotePage,
  type Note,
} from '@superdurable/connector-close';

interface NotePageSelection {
  leadId: string;
  skip?: number;
  limit?: number;
}

const ConnectionName = 'close';

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Read the first result when the page contains records."
class SelectNote implements Step<QueryResult<NotePage>> {
  readonly inputCodec = jsonCodec<QueryResult<NotePage>>();
  getStepType(): string {
    return 'SelectNote';
  }
  execute(_context: Context, result: QueryResult<NotePage>): StepDecision {
    const first = result.value.notes?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetNote'), { noteId: first.id });
  }
}

// dex:group group-id:close group-label:"Close"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnNote implements Step<QueryResult<Note>> {
  readonly inputCodec = jsonCodec<QueryResult<Note>>();
  getStepType(): string {
    return 'ReturnNote';
  }
  execute(_context: Context, result: QueryResult<Note>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first note on a selected page. */
export class NoteInspectionFlow implements Flow<NotePageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectNote();
  private readonly complete = new ReturnNote();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection<Pick<Operations, 'listNotes' | 'getNote'>>) {
    this.page = newListNotesStep<NotePageSelection>({
      stepType: 'ListNotes',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectNote'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Read the selected page of notes.',
      },
    });
    this.detail = newGetNoteStep<GetNoteInput>({
      stepType: 'GetNote',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnNote'),
      annotations: {
        groupId: 'close',
        groupLabel: 'Close',
        explanation: 'Look up the selected note by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'CloseNoteInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<NotePageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
