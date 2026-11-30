// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** A task returned by Todoist. */
public final class Task {
  /** Immutable task ID. */
  public final String id;

  /** Containing project ID. */
  public final String projectId;

  /** Task title. */
  public final String content;

  /** Task description. */
  public final String description;

  /** Whether Todoist marked the task complete. */
  public final boolean isCompleted;

  /** Construct the typed task projection. */
  @JsonCreator
  public Task(
      @JsonProperty("id") String id,
      @JsonProperty("projectId") String projectId,
      @JsonProperty("content") String content,
      @JsonProperty("description") String description,
      @JsonProperty("isCompleted") boolean isCompleted) {
    this.id = id == null ? "" : id;
    this.projectId = projectId == null ? "" : projectId;
    this.content = content == null ? "" : content;
    this.description = description == null ? "" : description;
    this.isCompleted = isCompleted;
  }

  static Task empty() {
    return new Task("", "", "", "", false);
  }
}
