// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** GetTaskInput selects a task by its non-secret Todoist ID. */
public final class GetTaskInput {
  /** Opaque task ID returned by Todoist. */
  public final String taskId;

  /** Construct the typed GetTaskInput value. */
  @JsonCreator
  public GetTaskInput(@JsonProperty("taskId") String taskId) {
    this.taskId = taskId == null ? "" : taskId;
  }
}
