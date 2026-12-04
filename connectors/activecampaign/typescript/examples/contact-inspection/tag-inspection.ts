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
  newListTagsStep,
  newGetTagStep,
  type Connection,
  type GetTagInput,
  type TagsPage,
  type TagMetadata,
} from '@superdurable/connector-activecampaign';

interface TagPageSelection {
  offset?: number;
  limit?: number;
}

const ConnectionName = 'activecampaign';

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Read the first result when the page contains records."
class SelectTag implements Step<QueryResult<TagsPage>> {
  readonly inputCodec = jsonCodec<QueryResult<TagsPage>>();
  getStepType(): string {
    return 'SelectTag';
  }
  execute(_context: Context, result: QueryResult<TagsPage>): StepDecision {
    const first = result.value.tags?.[0];
    if (!first) return gracefulComplete({ record: null });
    return goTo(new StepRef('GetTag'), { tagId: first.id });
  }
}

// dex:group group-id:activecampaign group-label:"ActiveCampaign"
// dex:explanation text:"Complete with the metadata returned by the detail query."
class ReturnTag implements Step<QueryResult<TagMetadata>> {
  readonly inputCodec = jsonCodec<QueryResult<TagMetadata>>();
  getStepType(): string {
    return 'ReturnTag';
  }
  execute(_context: Context, result: QueryResult<TagMetadata>): StepDecision {
    return gracefulComplete({ record: result.value });
  }
}

/** Inspect the first tag on a selected page. */
export class TagInspectionFlow implements Flow<TagPageSelection> {
  private readonly page;
  private readonly detail;
  private readonly select = new SelectTag();
  private readonly complete = new ReturnTag();

  /** Bind both provider Steps to the same project connection. */
  constructor(connection: Connection) {
    this.page = newListTagsStep<TagPageSelection>({
      stepType: 'ListTags',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectTag'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Read the selected page of tags.',
      },
    });
    this.detail = newGetTagStep<GetTagInput>({
      stepType: 'GetTag',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnTag'),
      annotations: {
        groupId: 'activecampaign',
        groupLabel: 'ActiveCampaign',
        explanation: 'Look up the selected tag by ID.',
      },
    });
  }
  /** Return the stable Dex Flow identity. */
  getFlowType(): string {
    return 'ActiveCampaignTagInspectionTypeScript';
  }
  /** Register the page read, selection, detail lookup and completion. */
  getSteps(): StepList<TagPageSelection> {
    return StepList.startStep(this.page).otherSteps(this.select, this.detail, this.complete);
  }
  /** This Flow carries its selection in Step inputs. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}
