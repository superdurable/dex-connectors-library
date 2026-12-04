// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** DeleteTaskInput identifies the task to delete, including its subtasks. */
public final class DeleteTaskInput {
  /** TaskID is the ID shown in Todoist Tasks or returned by the API. */
  public final String taskId;

  /** Construct the typed DeleteTaskInput value. */
  @JsonCreator
  public DeleteTaskInput(@JsonProperty("taskId") String taskId) {
    this.taskId = taskId == null ? "" : taskId;
  }
}
