// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.elasticsearch;

import com.fasterxml.jackson.annotation.*;
import java.util.*;

/** Requests metadata for all accessible non-hidden indices. */
@com.fasterxml.jackson.databind.annotation.JsonSerialize
public final class ListIndicesInput {
  /** Construct the ListIndicesInput value. */
  @JsonCreator
  public ListIndicesInput() {}

  static ListIndicesInput empty() {
    return new ListIndicesInput();
  }
}
