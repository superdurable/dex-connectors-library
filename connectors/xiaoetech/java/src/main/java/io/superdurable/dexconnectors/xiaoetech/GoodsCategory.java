// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import com.fasterxml.jackson.annotation.*;

/** Display metadata for a single root category. */
public final class GoodsCategory {
  /** Provider's category identifier. */
  public final long id;

  /** Category display title. */
  public final String title;

  /** Whether there are child categories. */
  public final boolean hasChildren;

  /** Restore a category from its public fields. */
  @JsonCreator
  public GoodsCategory(
      @JsonProperty("id") long id,
      @JsonProperty("title") String title,
      @JsonProperty("hasChildren") boolean hasChildren) {
    this.id = id;
    this.title = title;
    this.hasChildren = hasChildren;
  }
}
