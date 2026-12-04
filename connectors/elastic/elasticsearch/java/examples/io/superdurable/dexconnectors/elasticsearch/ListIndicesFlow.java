// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.elasticsearch.ElasticsearchSteps.ListIndicesResult;
import io.superdurable.dexconnectors.sdk.*;

/** List accessible non-hidden indices. */
public final class ListIndicesFlow implements Flow<ListIndicesFlow.Request> {
  /** Input accepted when starting this Flow. */
  @com.fasterxml.jackson.databind.annotation.JsonSerialize
  public static final class Request {}

  private final QueryStep<Request, ListIndicesInput, IndexList, ListIndicesResult> providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static elasticsearch connection. */
  public ListIndicesFlow(Query<ListIndicesInput, IndexList> operation) {
    providerStep =
        new QueryStep<Request, ListIndicesInput, IndexList, ListIndicesResult>(
            ElasticsearchSteps.newListIndicesStep(
                    "ListIndicesInElasticsearch",
                    Request.class,
                    new StepAnnotations(
                        "elasticsearch", "Elasticsearch", "List accessible non-hidden indices."),
                    operation,
                    new ConnectionRef("elasticsearch", "elasticsearch"),
                    request -> new ListIndicesInput())
                .branch("found", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaElasticsearchListIndices";
  }

  @Override
  public StepList<Request> getSteps() {
    return StepList.startStep(providerStep).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:elasticsearch group-label:"Elasticsearch"
  // dex:explanation text:"Complete with the Elasticsearch operation result."
  public static final class Complete implements Step<ListIndicesResult> {
    @Override
    public Class<ListIndicesResult> getInputType() {
      return ListIndicesResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListIndicesResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
