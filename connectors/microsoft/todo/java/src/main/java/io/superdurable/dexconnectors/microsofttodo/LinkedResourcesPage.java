// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Fetched linked resources, in provider order. */
public final class LinkedResourcesPage {
  /** All fetched resources within the collection limits. */
  public final List<LinkedResource> resources;

  /** Construct the LinkedResourcesPage value. */
  @JsonCreator
  public LinkedResourcesPage(
      @JsonProperty("resources") List<LinkedResource> resources) {
    this.resources = resources == null ? Collections.emptyList() : Collections.unmodifiableList(new ArrayList<>(resources));
  }
}
