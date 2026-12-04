// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.microsofttodo;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

/** A source item attached to a task. */
public final class LinkedResource {
  /** Stable linked-resource ID. */
  public final String id;
  /** Source item title. */
  public final String displayName;
  /** Source application name. */
  public final String applicationName;
  /** Item ID in the source application. */
  public final String externalId;
  /** Link to the item when available. */
  public final String webUrl;

  /** Construct the LinkedResource value. */
  @JsonCreator
  public LinkedResource(
      @JsonProperty("id") String id,
      @JsonProperty("displayName") String displayName,
      @JsonProperty("applicationName") String applicationName,
      @JsonProperty("externalId") String externalId,
      @JsonProperty("webUrl") String webUrl) {
    this.id = id == null ? "" : id;
    this.displayName = displayName == null ? "" : displayName;
    this.applicationName = applicationName == null ? "" : applicationName;
    this.externalId = externalId == null ? "" : externalId;
    this.webUrl = webUrl == null ? "" : webUrl;
  }
}
