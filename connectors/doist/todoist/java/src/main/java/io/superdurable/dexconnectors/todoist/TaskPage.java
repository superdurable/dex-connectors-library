// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** TaskPage contains one bounded page of tasks. */
public final class TaskPage {
  /** Tasks is the current page, possibly empty. */
  public final List<Task> tasks;

  /** NextCursor is blank when Todoist returns no continuation. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String nextCursor;

  /** Construct the typed TaskPage value. */
  @JsonCreator
  public TaskPage(
      @JsonProperty("tasks") List<Task> tasks, @JsonProperty("nextCursor") String nextCursor) {
    this.tasks = tasks == null ? Collections.emptyList() : tasks;
    this.nextCursor = nextCursor == null ? "" : nextCursor;
  }

  static TaskPage empty() {
    return new TaskPage(null, null);
  }
}
