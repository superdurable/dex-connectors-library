// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.todoist.DeleteTaskFlow.DeleteTaskRequest;
import io.superdurable.dexconnectors.todoist.TaskSteps.*;

/** Delete one task by its immutable ID. */
public final class DeleteTaskFlow implements Flow<DeleteTaskRequest> {
  /** Form input for this Todoist Flow. */
  public static final class DeleteTaskRequest {
    /** Selected Todoist task ID. */
    public String taskId;
  }

  private final MutationStep<
          DeleteTaskRequest, DeleteTaskInput, DeleteTaskOutcome, DeleteTaskResult>
      deletion;
  private final ReturnTask complete = new ReturnTask();

  /** Bind the Todoist deletion when the Worker registers this Flow. */
  public DeleteTaskFlow(Mutation<DeleteTaskInput, DeleteTaskOutcome> operation) {
    deletion =
        new MutationStep<DeleteTaskRequest, DeleteTaskInput, DeleteTaskOutcome, DeleteTaskResult>(
            TaskSteps.newDeleteTaskStep(
                    "DeleteTask",
                    DeleteTaskRequest.class,
                    new StepAnnotations(
                        "tasks", "Todoist task metadata", "Delete one task by its immutable ID."),
                    operation,
                    new ConnectionRef("todoist", "todoist"),
                    input -> new DeleteTaskInput(input.taskId))
                .branch("deleted", ReturnTask.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaTodoistDeleteTask";
  }

  @Override
  public StepList<DeleteTaskRequest> getSteps() {
    return StepList.startStep(deletion).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:tasks group-label:"Todoist task metadata"
  // dex:explanation text:"Return the Todoist result."
  public static final class ReturnTask implements Step<DeleteTaskResult> {
    @Override
    public Class<DeleteTaskResult> getInputType() {
      return DeleteTaskResult.class;
    }

    @Override
    public StepDecision execute(Context context, DeleteTaskResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
