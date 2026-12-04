// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import io.superdurable.dex.*;
import io.superdurable.dexconnectors.elasticsearch.ElasticsearchSteps.DeleteIndexResult;
import io.superdurable.dexconnectors.sdk.*;

/** Ensure the index is absent. */
public final class DeleteIndexFlow implements Flow<DeleteIndexFlow.Request> {
  /** Input accepted when starting this Flow. */
  public static final class Request {
    /** Concrete lowercase index name. */
    public String index;
  }

  private final MutationStep<Request, IndexNameInput, IndexResult, DeleteIndexResult> providerStep;
  private final Complete complete = new Complete();

  /** Bind the provider operation to the static elasticsearch connection. */
  public DeleteIndexFlow(Mutation<IndexNameInput, IndexResult> operation) {
    providerStep =
        new MutationStep<Request, IndexNameInput, IndexResult, DeleteIndexResult>(
            ElasticsearchSteps.newDeleteIndexStep(
                    "DeleteIndexInElasticsearch",
                    Request.class,
                    new StepAnnotations(
                        "elasticsearch", "Elasticsearch", "Ensure the index is absent."),
                    operation,
                    new ConnectionRef("elasticsearch", "elasticsearch"),
                    request -> new IndexNameInput(request.index))
                .branch("absent", Complete.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaElasticsearchDeleteIndex";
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
  public static final class Complete implements Step<DeleteIndexResult> {
    @Override
    public Class<DeleteIndexResult> getInputType() {
      return DeleteIndexResult.class;
    }

    @Override
    public StepDecision execute(Context context, DeleteIndexResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
