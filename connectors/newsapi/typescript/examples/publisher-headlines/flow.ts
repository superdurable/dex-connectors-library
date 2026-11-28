// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  Attribute, StepList, StepRef, goTo, gracefulComplete, jsonCodec,
  type Context, type Flow, type PersistenceSchema, type Step, type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newListSourcesStep, newGetTopHeadlinesStep,
  type Connection, type ListSourcesInput, type GetTopHeadlinesInput, type SourcesPage, type ArticlePage,
} from '@superdurable/connector-newsapi';

/** Named NewsAPI connection shared with the company-news example. */
export const ConnectionName = 'newsapi';
const headlines = new Attribute('newsapi-publisher-headlines', jsonCodec<ArticlePage>());

/** Return one headline page for the first twenty publishers that match the filters. */
export class PublisherHeadlinesFlow implements Flow<ListSourcesInput> {
  private readonly complete = new RecordHeadlines();
  private readonly choose;
  private readonly read;
  private readonly list;

  /** Bind source and headline queries to the supplied NewsAPI connection. */
  constructor(connection: Connection) {
    this.read = newGetTopHeadlinesStep<GetTopHeadlinesInput>({
      stepType: 'GetPublisherHeadlines',
      annotations: { groupId: 'newsapi', groupLabel: 'NewsAPI', explanation: 'Read the current headlines from the selected publishers.' },
      connection, connectionName: ConnectionName, mapToOperationInput: input => input,
      found: new StepRef("RecordPublisherHeadlines"),
    });
    this.choose = new ChoosePublishers();
    this.list = newListSourcesStep<ListSourcesInput>({
      stepType: 'ListNewsSources',
      annotations: { groupId: 'newsapi', groupLabel: 'NewsAPI', explanation: 'Find NewsAPI publishers matching the requested filters.' },
      connection, connectionName: ConnectionName, mapToOperationInput: input => input,
      listed: new StepRef("ChooseNewsPublishers"),
    });
  }

  /** Stable Dex Web Flow identity. */
  getFlowType(): string { return 'NewsAPIPublisherHeadlinesTypeScript'; }
  /** Register the source lookup, selection, headlines, and result Steps. */
  getSteps(): StepList<ListSourcesInput> {
    return StepList.startStep(this.list).otherSteps(this.choose, this.read, this.complete);
  }
  /** Persist the headline page returned to the caller. */
  getPersistenceSchema(): PersistenceSchema { return { attributes: [headlines] }; }
}

// dex:group group-id:newsapi group-label:"NewsAPI"
// dex:explanation text:"Choose up to twenty publisher IDs for the headline request."
class ChoosePublishers implements Step<QueryResult<SourcesPage>> {
  getStepType(): string { return 'ChooseNewsPublishers'; }
  execute(context: Context, input: QueryResult<SourcesPage>): StepDecision {
    const sources = (input.value.sources ?? []).map(source => source.id).filter(Boolean).slice(0, 20);
    if (!sources.length) {
      const page: ArticlePage = { totalResults: 0, page: 1, hasMore: false, articles: [] };
      headlines.set(context, page);
      return gracefulComplete(page);
    }
    return goTo(new StepRef("GetPublisherHeadlines"), { sources });
  }
}

// dex:group group-id:newsapi group-label:"NewsAPI"
// dex:explanation text:"Persist the headline page and return it to the caller."
class RecordHeadlines implements Step<QueryResult<ArticlePage>> {
  getStepType(): string { return 'RecordPublisherHeadlines'; }
  execute(context: Context, result: QueryResult<ArticlePage>): StepDecision {
    headlines.set(context, result.value);
    return gracefulComplete(result.value);
  }
}
