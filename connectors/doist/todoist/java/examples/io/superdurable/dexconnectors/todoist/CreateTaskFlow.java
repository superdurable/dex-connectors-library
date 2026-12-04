// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dex.*;
import io.superdurable.dexconnectors.sdk.*;
import io.superdurable.dexconnectors.todoist.CreateTaskFlow.CreateTaskRequest;
import io.superdurable.dexconnectors.todoist.TaskSteps.*;

/** Create a Todoist task. */
public final class CreateTaskFlow implements Flow<CreateTaskRequest> {
  /** Form input for this Todoist Flow. */
  public static final class CreateTaskRequest {
    /** Optional Todoist project ID. */
    public String projectId;

    /** Required task title. */
    public String content;

    /** Optional task description. */
    public String description;
  }

  private final MutationStep<CreateTaskRequest, CreateTaskInput, Task, CreateTaskResult> creation;
  private final ReturnTask complete = new ReturnTask();

  /** Bind the Todoist creation when the Worker registers this Flow. */
  public CreateTaskFlow(Mutation<CreateTaskInput, Task> operation) {
    creation =
        new MutationStep<CreateTaskRequest, CreateTaskInput, Task, CreateTaskResult>(
            TaskSteps.newCreateTaskStep(
                    "CreateTask",
                    CreateTaskRequest.class,
                    new StepAnnotations("tasks", "Todoist task metadata", "Create a Todoist task."),
                    operation,
                    new ConnectionRef("todoist", "todoist"),
                    input -> new CreateTaskInput(input.content, input.description, input.projectId))
                .branch("created", ReturnTask.class)
                .build()) {};
  }

  @Override
  public String getFlowType() {
    return "JavaTodoistCreateTask";
  }

  @Override
  public StepList<CreateTaskRequest> getSteps() {
    return StepList.startStep(creation).otherSteps(complete);
  }

  @Override
  public PersistenceSchema getPersistenceSchema() {
    return PersistenceSchema.of();
  }

  // dex:group group-id:tasks group-label:"Todoist task metadata"
  // dex:explanation text:"Return the Todoist result."
  public static final class ReturnTask implements Step<CreateTaskResult> {
    @Override
    public Class<CreateTaskResult> getInputType() {
      return CreateTaskResult.class;
    }

    @Override
    public StepDecision execute(Context context, CreateTaskResult result) {
      return StepDecision.gracefulComplete(result.getValue());
    }
  }
}
