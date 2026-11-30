// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ReopenedTask identifies the task reopened. */
public final class ReopenedTask {
  /** TaskID is the ID shown in Todoist Tasks or returned by the API. */
  public final String taskId;

  /** Construct the typed ReopenedTask value. */
  @JsonCreator
  public ReopenedTask(@JsonProperty("taskId") String taskId) {
    this.taskId = taskId == null ? "" : taskId;
  }
}
