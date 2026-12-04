// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** Select a list by its Graph ID. */
public final class GetTaskListInput {
  /** Graph list ID. */
  public final String listId;

  /** Construct the GetTaskListInput value. */
  @JsonCreator
  public GetTaskListInput(
      @JsonProperty("listId") String listId) {
    this.listId = listId == null ? "" : listId;
  }
}
