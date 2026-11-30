// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;

/** Absolute replacements for selected fields on one task. */
public final class UpdateTaskContentInput {
  /** Immutable Todoist task ID. */
  public final String taskId;

  /** Replacement title. Null preserves the current title. */
  @JsonInclude(JsonInclude.Include.NON_NULL)
  public final String content;

  /** Replacement description. Null preserves the current value and an empty string clears it. */
  @JsonInclude(JsonInclude.Include.NON_NULL)
  public final String description;

  /** Select a task and at least one replacement field. */
  @JsonCreator
  public UpdateTaskContentInput(
      @JsonProperty("taskId") String taskId,
      @JsonProperty("content") String content,
      @JsonProperty("description") String description) {
    this.taskId = taskId == null ? "" : taskId;
    this.content = content;
    this.description = description;
  }

  boolean matches(Task task) {
    return (content == null || content.equals(task.content))
        && (description == null || description.equals(task.description));
  }
}
