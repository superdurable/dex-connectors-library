// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Dex Step factories for Todoist. */
public final class TaskSteps {
  private TaskSteps() {}

  /** Concrete Dex Step input for a GetTask result. */
  public static final class GetTaskResult extends QueryResult<Task> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public GetTaskResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") Task value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the GetTask query to a named connection and configure its branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, GetTaskInput, Task, GetTaskResult> newGetTaskStep(
      String stepType,
      Class<I> inputType,
      StepAnnotations annotations,
      Query<GetTaskInput, Task> operation,
      ConnectionRef connection,
      Function<I, GetTaskInput> mapInput) {
    if (!"todoist".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Todoist connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, GetTaskResult::new);
  }

  /** Concrete Dex Step input for a ListTasks result. */
  public static final class ListTasksResult extends QueryResult<TaskPage> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ListTasksResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") TaskPage value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ListTasks query to a named connection and configure its branch targets. */
  public static <I>
      QueryStep.ConfigBuilder<I, ListTasksInput, TaskPage, ListTasksResult> newListTasksStep(
          String stepType,
          Class<I> inputType,
          StepAnnotations annotations,
          Query<ListTasksInput, TaskPage> operation,
          ConnectionRef connection,
          Function<I, ListTasksInput> mapInput) {
    if (!"todoist".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Todoist connection provider is invalid");
    }
    return QueryStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, ListTasksResult::new);
  }

  /** Concrete Dex Step input for a DeleteTask result. */
  public static final class DeleteTaskResult extends MutationResult<DeleteTaskOutcome> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public DeleteTaskResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") DeleteTaskOutcome value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the DeleteTask mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, DeleteTaskInput, DeleteTaskOutcome, DeleteTaskResult>
          newDeleteTaskStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<DeleteTaskInput, DeleteTaskOutcome> operation,
              ConnectionRef connection,
              Function<I, DeleteTaskInput> mapInput) {
    if (!"todoist".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Todoist connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, DeleteTaskResult::new);
  }

  /** Concrete Dex Step input for a CloseTask result. */
  public static final class CloseTaskResult extends MutationResult<ClosedTask> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public CloseTaskResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ClosedTask value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the CloseTask mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, CloseTaskInput, ClosedTask, CloseTaskResult> newCloseTaskStep(
          String stepType,
          Class<I> inputType,
          StepAnnotations annotations,
          Mutation<CloseTaskInput, ClosedTask> operation,
          ConnectionRef connection,
          Function<I, CloseTaskInput> mapInput) {
    if (!"todoist".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Todoist connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, CloseTaskResult::new);
  }

  /** Concrete Dex Step input for a ReopenTask result. */
  public static final class ReopenTaskResult extends MutationResult<ReopenedTask> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public ReopenTaskResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") ReopenedTask value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the ReopenTask mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, ReopenTaskInput, ReopenedTask, ReopenTaskResult>
          newReopenTaskStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<ReopenTaskInput, ReopenedTask> operation,
              ConnectionRef connection,
              Function<I, ReopenTaskInput> mapInput) {
    if (!"todoist".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Todoist connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, ReopenTaskResult::new);
  }

  /** Concrete Dex Step input for an UpdateTaskContent result. */
  public static final class UpdateTaskContentResult extends MutationResult<Task> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public UpdateTaskContentResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") Task value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the UpdateTaskContent mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, UpdateTaskContentInput, Task, UpdateTaskContentResult>
          newUpdateTaskContentStep(
              String stepType,
              Class<I> inputType,
              StepAnnotations annotations,
              Mutation<UpdateTaskContentInput, Task> operation,
              ConnectionRef connection,
              Function<I, UpdateTaskContentInput> mapInput) {
    if (!"todoist".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Todoist connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType,
        inputType,
        annotations,
        operation,
        connection,
        mapInput,
        UpdateTaskContentResult::new);
  }

  /** Concrete Dex Step input for a CreateTask result. */
  public static final class CreateTaskResult extends MutationResult<Task> {
    /** Restore the selected branch and its receipt from Dex. */
    @JsonCreator
    public CreateTaskResult(
        @JsonProperty("branch") String branch,
        @JsonProperty("value") Task value,
        @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Bind the CreateTask mutation to a named connection and configure its branch targets. */
  public static <I>
      MutationStep.ConfigBuilder<I, CreateTaskInput, Task, CreateTaskResult> newCreateTaskStep(
          String stepType,
          Class<I> inputType,
          StepAnnotations annotations,
          Mutation<CreateTaskInput, Task> operation,
          ConnectionRef connection,
          Function<I, CreateTaskInput> mapInput) {
    if (!"todoist".equals(connection.getProvider())) {
      throw new IllegalArgumentException("Todoist connection provider is invalid");
    }
    return MutationStep.newConfig(
        stepType, inputType, annotations, operation, connection, mapInput, CreateTaskResult::new);
  }
}
