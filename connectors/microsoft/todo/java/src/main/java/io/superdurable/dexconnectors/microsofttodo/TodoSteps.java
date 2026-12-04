// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.*;
import java.util.function.Function;

/** Operation-specific Step factories for a named Microsoft To Do connection. */
public final class TodoSteps {
  private TodoSteps() {}

  /** Typed ListTaskLists result containing the branch, value, receipt, and failure. */
  public static final class ListTaskListsResult extends QueryResult<TaskListsPage> {
    /** Restore a persisted ListTaskLists result. */
    @JsonCreator
    public ListTaskListsResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") TaskListsPage value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ListTaskLists with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListTaskListsInput, TaskListsPage, ListTaskListsResult> newListTaskListsStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListTaskListsInput, TaskListsPage> operation, ConnectionRef connection, Function<I, ListTaskListsInput> mapInput) {
    if (!TodoClient.PROVIDER.equals(connection.getProvider()))
      throw new IllegalArgumentException("Microsoft To Do requires a Microsoft connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListTaskListsResult::new);
  }

  /** Typed ListTasks result containing the branch, value, receipt, and failure. */
  public static final class ListTasksResult extends QueryResult<TasksPage> {
    /** Restore a persisted ListTasks result. */
    @JsonCreator
    public ListTasksResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") TasksPage value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ListTasks with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListTasksInput, TasksPage, ListTasksResult> newListTasksStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListTasksInput, TasksPage> operation, ConnectionRef connection, Function<I, ListTasksInput> mapInput) {
    if (!TodoClient.PROVIDER.equals(connection.getProvider()))
      throw new IllegalArgumentException("Microsoft To Do requires a Microsoft connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListTasksResult::new);
  }

  /** Typed GetTaskList result containing the branch, value, receipt, and failure. */
  public static final class GetTaskListResult extends QueryResult<TaskList> {
    /** Restore a persisted GetTaskList result. */
    @JsonCreator
    public GetTaskListResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") TaskList value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure GetTaskList with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, GetTaskListInput, TaskList, GetTaskListResult> newGetTaskListStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<GetTaskListInput, TaskList> operation, ConnectionRef connection, Function<I, GetTaskListInput> mapInput) {
    if (!TodoClient.PROVIDER.equals(connection.getProvider()))
      throw new IllegalArgumentException("Microsoft To Do requires a Microsoft connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, GetTaskListResult::new);
  }

  /** Typed GetTask result containing the branch, value, receipt, and failure. */
  public static final class GetTaskResult extends QueryResult<Task> {
    /** Restore a persisted GetTask result. */
    @JsonCreator
    public GetTaskResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") Task value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure GetTask with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, GetTaskInput, Task, GetTaskResult> newGetTaskStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<GetTaskInput, Task> operation, ConnectionRef connection, Function<I, GetTaskInput> mapInput) {
    if (!TodoClient.PROVIDER.equals(connection.getProvider()))
      throw new IllegalArgumentException("Microsoft To Do requires a Microsoft connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, GetTaskResult::new);
  }

  /** Typed ListLinkedResources result containing the branch, value, receipt, and failure. */
  public static final class ListLinkedResourcesResult extends QueryResult<LinkedResourcesPage> {
    /** Restore a persisted ListLinkedResources result. */
    @JsonCreator
    public ListLinkedResourcesResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") LinkedResourcesPage value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure ListLinkedResources with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, ListLinkedResourcesInput, LinkedResourcesPage, ListLinkedResourcesResult> newListLinkedResourcesStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<ListLinkedResourcesInput, LinkedResourcesPage> operation, ConnectionRef connection, Function<I, ListLinkedResourcesInput> mapInput) {
    if (!TodoClient.PROVIDER.equals(connection.getProvider()))
      throw new IllegalArgumentException("Microsoft To Do requires a Microsoft connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, ListLinkedResourcesResult::new);
  }

  /** Typed GetLinkedResource result containing the branch, value, receipt, and failure. */
  public static final class GetLinkedResourceResult extends QueryResult<LinkedResource> {
    /** Restore a persisted GetLinkedResource result. */
    @JsonCreator
    public GetLinkedResourceResult(@JsonProperty("branch") String branch,
        @JsonProperty("value") LinkedResource value, @JsonProperty("receipt") Receipt receipt,
        @JsonProperty("failure") Failure failure) {
      super(branch, value, receipt, failure);
    }
  }

  /** Configure GetLinkedResource with a named connection, input mapping and branch targets. */
  public static <I> QueryStep.ConfigBuilder<I, GetLinkedResourceInput, LinkedResource, GetLinkedResourceResult> newGetLinkedResourceStep(
      String stepType, Class<I> inputType, StepAnnotations annotations,
      Query<GetLinkedResourceInput, LinkedResource> operation, ConnectionRef connection, Function<I, GetLinkedResourceInput> mapInput) {
    if (!TodoClient.PROVIDER.equals(connection.getProvider()))
      throw new IllegalArgumentException("Microsoft To Do requires a Microsoft connection");
    return QueryStep.newConfig(stepType, inputType, annotations, operation, connection, mapInput, GetLinkedResourceResult::new);
  }
}
