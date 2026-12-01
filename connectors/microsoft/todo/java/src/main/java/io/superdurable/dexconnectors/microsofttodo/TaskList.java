// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A Microsoft To Do task list. */
public final class TaskList {
  /** Stable list ID. */
  public final String id;
  /** List name. */
  public final String displayName;

  /** Construct the TaskList value. */
  @JsonCreator
  public TaskList(
      @JsonProperty("id") String id,
      @JsonProperty("displayName") String displayName) {
    this.id = id == null ? "" : id;
    this.displayName = displayName == null ? "" : displayName;
  }
}
