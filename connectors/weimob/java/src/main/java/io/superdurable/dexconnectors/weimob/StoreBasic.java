// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.weimob;

import com.fasterxml.jackson.annotation.*;

/** Public profile of the store authorized to the application. */
public final class StoreBasic {
  /** Weimob BOS identifier. */
  @JsonProperty("storeID")
  public final long storeId;

  /** Store display name. */
  public final String name;

  /** Optional logo URL. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String logo;

  /** Optional store introduction. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String description;

  /** Restore a store profile from a Query result. */
  @JsonCreator
  public StoreBasic(
      @JsonProperty("storeID") long storeId,
      @JsonProperty("name") String name,
      @JsonProperty("logo") String logo,
      @JsonProperty("description") String description) {
    this.storeId = storeId;
    this.name = name;
    this.logo = logo == null ? "" : logo;
    this.description = description == null ? "" : description;
  }
}
