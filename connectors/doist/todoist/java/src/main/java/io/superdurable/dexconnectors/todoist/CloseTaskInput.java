// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** CloseTaskInput identifies the task to close. */
public final class CloseTaskInput {
  /** TaskID is the ID shown in Todoist Tasks or returned by the API. */
  public final String taskId;

  /** Construct the typed CloseTaskInput value. */
  @JsonCreator
  public CloseTaskInput(@JsonProperty("taskId") String taskId) {
    this.taskId = taskId == null ? "" : taskId;
  }
}
