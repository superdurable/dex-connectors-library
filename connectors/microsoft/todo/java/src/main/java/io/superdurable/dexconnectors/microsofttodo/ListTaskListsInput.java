// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonAnyGetter;

/** Request the authorized account’s To Do lists. */
public final class ListTaskListsInput {

  /** Construct the ListTaskListsInput value. */
  public ListTaskListsInput() {
  }

  /** Serialize this request as an empty JSON object. */
  @JsonAnyGetter
  public java.util.Map<String, Object> fields() {
    return java.util.Collections.emptyMap();
  }
}
