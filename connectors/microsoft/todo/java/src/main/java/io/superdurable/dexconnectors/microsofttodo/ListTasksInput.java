// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select tasks in one list. */
public final class ListTasksInput {
  /** Graph list ID. */
  public final String listId;

  /** Construct the ListTasksInput value. */
  @JsonCreator
  public ListTasksInput(
      @JsonProperty("listId") String listId) {
    this.listId = listId == null ? "" : listId;
  }
}
