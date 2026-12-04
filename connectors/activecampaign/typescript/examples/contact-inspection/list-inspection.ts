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
  newListListsStep,
  newGetListStep,
  type Connection,
  type GetListInput,
  type ListsPage,
  type ListMetadata,
} from '@superdurable/connector-activecampaign';

interface ListPageSelection {
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectList implements Step<QueryResult<ListsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<ListsPage>>();
  getStepType(): string {
    return 'SelectList';
  }
  execute(_context: Context, result: QueryResult<ListsPage>): StepDecision {
    const first = result.value.lists?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetList'), { listId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnList implements Step<QueryResult<ListMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<ListMetadata>>();
  getStepType(): string {
    return 'ReturnList';
  }
  execute(_context: Context, result: QueryResult<ListMetadata>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first list on a selected page. */
export class ListInspectionFlow implements Flow<ListPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectList();
  private readonly complete = new ReturnList();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListListsStep<ListPageSelection>({
      stepType: 'ListLists',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectList'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of lists.',
      },
    });
    this.detail = newGetListStep<GetListInput>({
      stepType: 'GetList',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnList'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected list by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignListInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<ListPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
