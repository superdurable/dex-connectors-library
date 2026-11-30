// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.todoist.CloseTaskFlow.CloseTaskRequest;
import io.superdurable.dexconnectors.todoist.TaskSteps.*;

/** Close one task by its immutable ID. */
public final class CloseTaskFlow implements Flow<CloseTaskRequest> {
  /** Form input for this Todoist Flow. */
  public static final class CloseTaskRequest {
    /** Selected Todoist task ID. */
    public String taskId;
  }

  private final MutationStep<CloseTaskRequest, CloseTaskInput, ClosedTask, CloseTaskResult>
      statusChange;
  private final ReturnTask complete = new ReturnTask();

  /** Bind the Todoist status change when the Worker registers this Flow. */
  public CloseTaskFlow(Mutation<CloseTaskInput, ClosedTask> operation) {
    statusChange =
        new MutationStep<CloseTaskRequest, CloseTaskInput, ClosedTask, CloseTaskResult>(
            TaskSteps.newCloseTaskStep(
                    "CloseTask",
                    CloseTaskRequest.class,
                    new StepAnnotations(
                        "tasks", "Todoist task metadata", "Close one task by its immutable ID."),
                    operation,
                    new ConnectionRef("todoist", "todoist"),
                    input -> new CloseTaskInput(input.taskId))
                .branch("closed", ReturnTask.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaTodoistCloseTask";
  }

  @Override
  public StepList<CloseTaskRequest> getSteps() {
    return StepList.startStep(statusChange).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:tasks group-label:"Todoist task metadata"
  // dex:explanation text:"Return the Todoist result."
  public static final class ReturnTask implements Step<CloseTaskResult> {
    @Override
    public Class<CloseTaskResult> getInputType() {
      return CloseTaskResult.class;
    }

    @Override
    public StepDecision execute(Context context, CloseTaskResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
