// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.todoist.ReopenTaskFlow.ReopenTaskRequest;
import io.superdurable.dexconnectors.todoist.TaskSteps.*;

/** Reopen one task by its immutable ID. */
public final class ReopenTaskFlow implements Flow<ReopenTaskRequest> {
  /** Form input for this Todoist Flow. */
  public static final class ReopenTaskRequest {
    /** Selected Todoist task ID. */
    public String taskId;
  }

  private final MutationStep<ReopenTaskRequest, ReopenTaskInput, ReopenedTask, ReopenTaskResult>
      statusChange;
  private final ReturnTask complete = new ReturnTask();

  /** Bind the Todoist status change when the Worker registers this Flow. */
  public ReopenTaskFlow(Mutation<ReopenTaskInput, ReopenedTask> operation) {
    statusChange =
        new MutationStep<ReopenTaskRequest, ReopenTaskInput, ReopenedTask, ReopenTaskResult>(
            TaskSteps.newReopenTaskStep(
                    "ReopenTask",
                    ReopenTaskRequest.class,
                    new StepAnnotations(
                        "tasks", "Todoist task metadata", "Reopen one task by its immutable ID."),
                    operation,
                    new ConnectionRef("todoist", "todoist"),
                    input -> new ReopenTaskInput(input.taskId))
                .branch("reopened", ReturnTask.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaTodoistReopenTask";
  }

  @Override
  public StepList<ReopenTaskRequest> getSteps() {
    return StepList.startStep(statusChange).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:tasks group-label:"Todoist task metadata"
  // dex:explanation text:"Return the Todoist result."
  public static final class ReturnTask implements Step<ReopenTaskResult> {
    @Override
    public Class<ReopenTaskResult> getInputType() {
      return ReopenTaskResult.class;
    }

    @Override
    public StepDecision execute(Context context, ReopenTaskResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
