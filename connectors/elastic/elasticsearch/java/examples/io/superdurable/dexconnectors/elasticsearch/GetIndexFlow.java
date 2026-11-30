// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.elasticsearch.ElasticsearchSteps.GetIndexResult;
import io.superdurable.dexconnectors.sdk.*;

/** Read metadata for one concrete index. */
public final class GetIndexFlow implements Flow<GetIndexFlow.Request> {
  /** Input accepted when starting this Flow. */
  public static final class Request {
    /** Concrete lowercase index name. */
    public String index;
  }

  private final QueryStep<Request, IndexNameInput, IndexDetails, GetIndexResult> providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static elasticsearch connection. */
  public GetIndexFlow(Query<IndexNameInput, IndexDetails> operation) {
    providerStep =
        new QueryStep<Request, IndexNameInput, IndexDetails, GetIndexResult>(
            ElasticsearchSteps.newGetIndexStep(
                    "GetIndexInElasticsearch",
                    Request.class,
                    new StepAnnotations(
                        "elasticsearch", "Elasticsearch", "Read metadata for one concrete index."),
                    operation,
                    new ConnectionRef("elasticsearch", "elasticsearch"),
                    request -> new IndexNameInput(request.index))
                .branch("found", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaElasticsearchGetIndex";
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
  public static final class Complete implements Step<GetIndexResult> {
    @Override
    public Class<GetIndexResult> getInputType() {
      return GetIndexResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetIndexResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
