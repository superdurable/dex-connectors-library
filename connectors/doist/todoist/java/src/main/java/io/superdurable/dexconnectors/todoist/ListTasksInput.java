// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.todoist;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** ListTasksInput selects one page of visible tasks. */
public final class ListTasksInput {
  /** Project ID, or blank for all accessible projects. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String projectId;

  /** Cursor is the previous page's opaque cursor; blank starts at the first page. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final String cursor;

  /** Limit is 1 through 200; zero uses Todoist's default of 50. */
  @JsonInclude(JsonInclude.Include.NON_DEFAULT)
  public final long limit;

  /** Construct the typed ListTasksInput value. */
  @JsonCreator
  public ListTasksInput(
      @JsonProperty("projectId") String projectId,
      @JsonProperty("cursor") String cursor,
      @JsonProperty("limit") long limit) {
    this.projectId = projectId == null ? "" : projectId;
    this.cursor = cursor == null ? "" : cursor;
    this.limit = limit;
  }
}
