// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import { Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec, type Context, type Flow, type PersistenceSchema, type Step, type StepDecision } from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import { z } from 'zod';
import { newGetLiveCollectionItemStep, newListLiveCollectionItemsStep, type Connection, type GetCollectionItemInput, type GetCollectionItemOutput, type ListCollectionItemsOutput } from '@superdurable/connector-webflow';

/** Static Webflow connection shared by the published-content Steps. */
export const ConnectionName = 'webflow';

/** Collection page selected when starting the published-item Flow. */
export interface PublishedPageRequest {
  /** Webflow CMS collection ID, formatted as 24 hexadecimal characters. */
  collectionId: string;
  /** Maximum number of items, up to 100. Zero uses the provider default. */
  limit?: number;
  /** Zero-based page offset. */
  offset?: number;
}

const collectionId = new Attribute<string>('webflow-published-collection-id', jsonCodec<string>());
const publishedPage = z.object({ items: z.array(z.object({ id: z.string() })) });

// dex:group group-id:webflow group-label:"Webflow"
// dex:explanation text:"Keep the collection ID for reading the first published item."
class SelectPublishedPage implements Step<PublishedPageRequest> {
  getStepType(): string { return 'SelectWebflowPublishedPage'; }
  execute(context: Context, input: PublishedPageRequest): StepDecision {
    collectionId.set(context, input.collectionId);
    return goTo(new StepRef('ListWebflowPublishedItems'), input);
  }
}

// dex:group group-id:webflow group-label:"Webflow"
// dex:explanation text:"Read the first item on this page, or complete when it is empty."
class SelectPublishedItem implements Step<QueryResult<ListCollectionItemsOutput>> {
  getStepType(): string { return 'SelectWebflowPublishedItem'; }
  execute(context: Context, result: QueryResult<ListCollectionItemsOutput>): StepDecision {
    const [first] = publishedPage.parse(result.value.data).items;
    if (!first) return gracefulComplete({ data: null });
    return goTo(new StepRef('ReadWebflowPublishedItem'), { collectionId: collectionId.get(context), itemId: first.id });
  }
}

// dex:group group-id:webflow group-label:"Webflow"
// dex:explanation text:"Return the published item including its current field data."
class ReturnPublishedItem implements Step<QueryResult<GetCollectionItemOutput>> {
  getStepType(): string { return 'ReturnWebflowPublishedItem'; }
  execute(_context: Context, result: QueryResult<GetCollectionItemOutput>): StepDecision {
    return gracefulComplete(result.value);
  }
}

/** Read the first published item on a chosen collection page through the named connection. */
export class PublishedItemFlow implements Flow<PublishedPageRequest> {
  private readonly start = new SelectPublishedPage();
  private readonly select = new SelectPublishedItem();
  private readonly complete = new ReturnPublishedItem();
  private readonly listItems;
  private readonly getItem;

  constructor(connection: Connection) {
    this.listItems = newListLiveCollectionItemsStep<PublishedPageRequest>({
      stepType: 'ListWebflowPublishedItems', connection, connectionName: ConnectionName,
      annotations: { groupId: 'webflow', groupLabel: 'Webflow', explanation: 'List one page of published collection items.' },
      mapToOperationInput: page => page, listed: new StepRef('SelectWebflowPublishedItem'),
    });
    this.getItem = newGetLiveCollectionItemStep<GetCollectionItemInput>({
      stepType: 'ReadWebflowPublishedItem', connection, connectionName: ConnectionName,
      annotations: { groupId: 'webflow', groupLabel: 'Webflow', explanation: 'Read the selected published CMS item.' },
      mapToOperationInput: item => item, found: new StepRef('ReturnWebflowPublishedItem'),
    });
  }
  getFlowType(): string { return 'WebflowPublishedItem'; }
  getSteps(): StepList<PublishedPageRequest> {
    return StepList.startStep(this.start).otherSteps(this.listItems, this.select, this.getItem, this.complete);
  }
  getPersistenceSchema(): PersistenceSchema { return { attributes: [collectionId] }; }
}
