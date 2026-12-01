// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Fetched task lists, in provider order. */
public final class TaskListsPage {
  /** All fetched lists within the collection limits. */
  public final List<TaskList> lists;

  /** Construct the TaskListsPage value. */
  @JsonCreator
  public TaskListsPage(
      @JsonProperty("lists") List<TaskList> lists) {
    this.lists = lists == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(lists));
  }
}
