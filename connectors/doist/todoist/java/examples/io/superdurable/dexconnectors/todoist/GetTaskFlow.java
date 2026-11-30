// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.todoist.GetTaskFlow.GetTaskRequest;
import io.superdurable.dexconnectors.todoist.TaskSteps.*;

/** Read one task by its immutable ID. */
public final class GetTaskFlow implements Flow<GetTaskRequest> {
  /** Form input for this Todoist Flow. */
  public static final class GetTaskRequest {
    /** Selected Todoist task ID. */
    public String taskId;
  }

  private final QueryStep<GetTaskRequest, GetTaskInput, Task, GetTaskResult> query;
  private final ReturnTask complete = new ReturnTask();

  /** Bind the Todoist query when the Worker registers this Flow. */
  public GetTaskFlow(Query<GetTaskInput, Task> operation) {
    query =
        new QueryStep<GetTaskRequest, GetTaskInput, Task, GetTaskResult>(
            TaskSteps.newGetTaskStep(
                    "GetTask",
                    GetTaskRequest.class,
                    new StepAnnotations(
                        "tasks", "Todoist task metadata", "Read one task by its immutable ID."),
                    operation,
                    new ConnectionRef("todoist", "todoist"),
                    input -> new GetTaskInput(input.taskId))
                .branch("found", ReturnTask.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaTodoistGetTask";
  }

  @Override
  public StepList<GetTaskRequest> getSteps() {
    return StepList.startStep(query).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:tasks group-label:"Todoist task metadata"
  // dex:explanation text:"Return the Todoist result."
  public static final class ReturnTask implements Step<GetTaskResult> {
    @Override
    public Class<GetTaskResult> getInputType() {
      return GetTaskResult.class;
    }

    @Override
    public StepDecision execute(Context context, GetTaskResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
