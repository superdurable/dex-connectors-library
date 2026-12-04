// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.opensearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.opensearch.OpenSearchSteps.SearchDocumentsResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read a bounded page of search results. */
public final class SearchDocumentsFlow implements Flow<SearchDocumentsFlow.Request> {
  /** Input accepted when starting this Flow. */
  public static final class Request {
    /** Concrete lowercase index name. */
    public String index;

    /** Lucene query string. */
    public String query;

    /** Hit limit. Zero selects ten. */
    public long size;

    /** Offset into the result window. */
    public long from;
  }

  private final QueryStep<Request, SearchDocumentsInput, SearchPage, SearchDocumentsResult>
      providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static opensearch connection. */
  public SearchDocumentsFlow(Query<SearchDocumentsInput, SearchPage> operation) {
    providerStep =
        new QueryStep<Request, SearchDocumentsInput, SearchPage, SearchDocumentsResult>(
            OpenSearchSteps.newSearchDocumentsStep(
                    "SearchDocumentsInOpenSearch",
                    Request.class,
                    new StepAnnotations(
                        "opensearch", "OpenSearch", "Read a bounded page of search results."),
                    operation,
                    new ConnectionRef("opensearch", "opensearch"),
                    request ->
                        new SearchDocumentsInput(
                            request.index, request.query, request.size, request.from))
                .branch("found", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaOpenSearchSearchDocuments";
  }

  @Override
  public StepList<Request> getSteps() {
    return StepList.startStep(providerStep).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:opensearch group-label:"OpenSearch"
  // dex:explanation text:"Complete with the OpenSearch operation result."
  public static final class Complete implements Step<SearchDocumentsResult> {
    @Override
    public Class<SearchDocumentsResult> getInputType() {
      return SearchDocumentsResult.class;
    }

    @Override
    public StepDecision execute(Context context, SearchDocumentsResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
