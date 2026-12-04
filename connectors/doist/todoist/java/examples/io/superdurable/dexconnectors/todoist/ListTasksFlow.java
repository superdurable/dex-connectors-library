// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.todoist.ListTasksFlow.ListTasksRequest;
import io.superdurable.dexconnectors.todoist.TaskSteps.*;

/** List one page of tasks. */
public final class ListTasksFlow implements Flow<ListTasksRequest> {
  /** Form input for this Todoist Flow. */
  public static final class ListTasksRequest {
    /** Optional project ID. */
    public String projectId;

    /** Continuation cursor. */
    public String cursor;

    /** Maximum page size. */
    public long limit;
  }

  private final QueryStep<ListTasksRequest, ListTasksInput, TaskPage, ListTasksResult> query;
  private final ReturnTaskPage complete = new ReturnTaskPage();

  /** Bind the Todoist query when the Worker registers this Flow. */
  public ListTasksFlow(Query<ListTasksInput, TaskPage> operation) {
    query =
        new QueryStep<ListTasksRequest, ListTasksInput, TaskPage, ListTasksResult>(
            TaskSteps.newListTasksStep(
                    "ListTasks",
                    ListTasksRequest.class,
                    new StepAnnotations(
                        "tasks", "Todoist task metadata", "List one page of tasks."),
                    operation,
                    new ConnectionRef("todoist", "todoist"),
                    input -> new ListTasksInput(input.projectId, input.cursor, input.limit))
                .branch("listed", ReturnTaskPage.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaTodoistListTasks";
  }

  @Override
  public StepList<ListTasksRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:tasks group-label:"Todoist task metadata"
  // dex:explanation text:"Return the Todoist result."
  public static final class ReturnTaskPage implements Step<ListTasksResult> {
    @Override
    public Class<ListTasksResult> getInputType() {
      return ListTasksResult.class;
    }

    @Override
    public StepDecision execute(Context context, ListTasksResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
