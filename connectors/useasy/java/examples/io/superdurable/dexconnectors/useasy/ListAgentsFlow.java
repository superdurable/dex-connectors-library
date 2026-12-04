// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.useasy;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.useasy.AgentSteps.*;
import io.superdurable.dexconnectors.useasy.ListAgentsFlow.ListAgentsRequest;

/** List one page of agent metadata. */
public final class ListAgentsFlow implements Flow<ListAgentsRequest> {
  /** Form input for this Useasy Flow. */
  public static final class ListAgentsRequest {
    /** One-based page number. */
    public long page;

    /** Requested page size. */
    public long pageSize;
  }

  private final QueryStep<ListAgentsRequest, ListAgentsInput, ListAgentsOutput, ListAgentsResult>
      query;
  private final ReturnListAgentsOutput complete = new ReturnListAgentsOutput();

  /** Bind the Useasy query when the Worker registers this Flow. */
  public ListAgentsFlow(Query<ListAgentsInput, ListAgentsOutput> operation) {
    query =
        new QueryStep<ListAgentsRequest, ListAgentsInput, ListAgentsOutput, ListAgentsResult>(
            AgentSteps.newListAgentsStep(
                    "ListAgents",
                    ListAgentsRequest.class,
                    new StepAnnotations(
                        "agents", "Useasy agents", "List one page of agent metadata."),
                    operation,
                    new ConnectionRef("useasy", "useasy"),
                    input -> new ListAgentsInput(input.page, input.pageSize))
                .branch("listed", ReturnListAgentsOutput.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaUseasyListAgents";
  }

  @Override
  public StepList<ListAgentsRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:agents group-label:"Useasy agents"
  // dex:explanation text:"Return the selected page of agent metadata."
  public static final class ReturnListAgentsOutput implements Step<ListAgentsResult> {
    @Override
    public Class<ListAgentsResult> getInputType() {
      return ListAgentsResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListAgentsResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
