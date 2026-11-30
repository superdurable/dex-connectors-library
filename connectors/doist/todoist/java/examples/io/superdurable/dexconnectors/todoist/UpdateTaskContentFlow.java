// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.todoist.TaskSteps.*;
import io.superdurable.dexconnectors.todoist.UpdateTaskContentFlow.UpdateTaskContentRequest;

/** Replace the specified task fields. */
public final class UpdateTaskContentFlow implements Flow<UpdateTaskContentRequest> {
  /** Form input for this Todoist Flow. */
  public static final class UpdateTaskContentRequest {
    /** Selected Todoist task ID. */
    public String taskId;

    /** Optional replacement title. */
    public String content;

    /** Optional replacement description. Blank clears it. */
    public String description;
  }

  private final MutationStep<
          UpdateTaskContentRequest, UpdateTaskContentInput, Task, UpdateTaskContentResult>
      update;
  private final ReturnTask complete = new ReturnTask();

  /** Bind the Todoist task update when the Worker registers this Flow. */
  public UpdateTaskContentFlow(Mutation<UpdateTaskContentInput, Task> operation) {
    update =
        new MutationStep<
            UpdateTaskContentRequest, UpdateTaskContentInput, Task, UpdateTaskContentResult>(
            TaskSteps.newUpdateTaskContentStep(
                    "UpdateTaskContent",
                    UpdateTaskContentRequest.class,
                    new StepAnnotations(
                        "tasks", "Todoist task metadata", "Replace the specified task fields."),
                    operation,
                    new ConnectionRef("todoist", "todoist"),
                    input ->
                        new UpdateTaskContentInput(input.taskId, input.content, input.description))
                .branch("updated", ReturnTask.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaTodoistUpdateTaskContent";
  }

  @Override
  public StepList<UpdateTaskContentRequest> getSteps() {
    return StepList.startStep(update).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:tasks group-label:"Todoist task metadata"
  // dex:explanation text:"Return the Todoist result."
  public static final class ReturnTask implements Step<UpdateTaskContentResult> {
    @Override
    public Class<UpdateTaskContentResult> getInputType() {
      return UpdateTaskContentResult.class;
    }

    @Override
    public StepDecision execute(Context context, UpdateTaskContentResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
