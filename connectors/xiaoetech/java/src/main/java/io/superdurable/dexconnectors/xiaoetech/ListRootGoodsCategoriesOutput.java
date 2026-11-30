// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.xiaoetech;

import com.fasterxml.jackson.annotation.*;
import java.util.List;

/** The store's root goods categories in provider order. */
public final class ListRootGoodsCategoriesOutput {
  /** List of top-level categories. */
  public final List<GoodsCategory> categories;

  /** Construct a result from the returned categories. */
  @JsonCreator
  public ListRootGoodsCategoriesOutput(@JsonProperty("categories") List<GoodsCategory> categories) {
    this.categories = categories;
  }
}
