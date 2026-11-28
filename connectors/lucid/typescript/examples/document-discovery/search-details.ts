// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

import {
  StepList,
  StepRef,
  goTo,
  gracefulComplete,
  type Context,
  type Flow,
  type PersistenceSchema,
  type Step,
  type StepDecision,
} from '@superdurable/dex';
import type { QueryResult } from '@superdurable/connectors-sdk';
import {
  newSearchDocumentsStep,
  newGetDocumentStep,
  type Connection,
  type DocumentsPage,
  type DocumentDetails,
  type GetDocumentInput,
} from '@superdurable/connector-lucid';
const ConnectionName = 'lucid';

/** Keywords and optional opaque page token for the search. */
export interface SearchRequest {
  /** One to 400 keyword characters. */
  keywords: string;
  /** Select another page using its returned token. */
  pageToken?: string;
}

/** Search accessible Lucid documents and read the first match's metadata. */
export class SearchDocumentDetailsFlow implements Flow<SearchRequest> {
  private readonly search;
  private readonly get;
  private readonly select = new SelectLucidDocument();
  private readonly complete = new ReturnLucidDocument();

  /** Bind both queries to the static Lucid connection. */
  constructor(connection: Connection) {
    this.search = newSearchDocumentsStep<SearchRequest>({
      stepType: 'SearchLucidDocuments',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      listed: new StepRef('SelectLucidDocument'),
      annotations: { groupId: 'lucid', groupLabel: 'Lucid', explanation: 'Search documents by keyword.' },
    });
    this.get = newGetDocumentStep<GetDocumentInput>({
      stepType: 'GetLucidDocument',
      connection,
      connectionName: ConnectionName,
      mapToOperationInput: (request) => request,
      found: new StepRef('ReturnLucidDocument'),
      annotations: { groupId: 'lucid', groupLabel: 'Lucid', explanation: "Read the first match's metadata." },
    });
  }
  /** Return the registered Flow identity. */
  getFlowType(): string {
    return 'LucidSearchDocumentDetailsTypeScript';
  }
  /** Register both Queries and their result handlers. */
  getSteps(): StepList<SearchRequest> {
    return StepList.startStep(this.search).otherSteps(this.select, this.get, this.complete);
  }
  /** The Flow returns its result directly. */
  getPersistenceSchema(): PersistenceSchema {
    return {};
  }
}

// dex:group group-id:lucid group-label:"Lucid"
// dex:explanation text:"Read details for the first match, or complete if the search page is empty."
class SelectLucidDocument implements Step<QueryResult<DocumentsPage>> {
  getStepType(): string {
    return 'SelectLucidDocument';
  }
  execute(_context: Context, result: QueryResult<DocumentsPage>): StepDecision {
    const first = result.value.documents?.[0];
    if (!first) return gracefulComplete({ document: null });
    return goTo(new StepRef('GetLucidDocument'), { id: first.id });
  }
}

// dex:group group-id:lucid group-label:"Lucid"
// dex:explanation text:"Return the selected document's metadata."
class ReturnLucidDocument implements Step<QueryResult<DocumentDetails>> {
  getStepType(): string {
    return 'ReturnLucidDocument';
  }
  execute(_context: Context, result: QueryResult<DocumentDetails>): StepDecision {
    return gracefulComplete({ document: result.value });
  }
}
