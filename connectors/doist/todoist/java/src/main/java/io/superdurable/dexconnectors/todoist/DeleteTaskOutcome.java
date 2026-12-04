// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** DeleteTaskOutcome identifies the task deleted or already absent. */
public final class DeleteTaskOutcome {
  /** TaskID is the ID shown in Todoist Tasks or returned by the API. */
  public final String taskId;

  /** Construct the typed DeleteTaskOutcome value. */
  @JsonCreator
  public DeleteTaskOutcome(@JsonProperty("taskId") String taskId) {
    this.taskId = taskId == null ? "" : taskId;
  }
}
