// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Fetched tasks, in provider order. */
public final class TasksPage {
  /** All fetched tasks within the collection limits. */
  public final List<Task> tasks;

  /** Construct the TasksPage value. */
  @JsonCreator
  public TasksPage(
      @JsonProperty("tasks") List<Task> tasks) {
    this.tasks = tasks == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(tasks));
  }
}
