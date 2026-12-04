// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.annotation.*;
import java.util.List;

/** Change to the connected member since the last committed poll. */
@JsonPropertyOrder({"subject", "previous", "current", "changedFields"})
public final class ProfileChangedEvent {
  /** Connected member identifier. */
  public final String subject;

  /** Last committed profile. */
  public final ProfileClaims previous;

  /** Newly observed profile. */
  public final ProfileClaims current;

  /** Changed claim names in the order defined by the connector. */
  public final List<String> changedFields;

  /** Construct the ProfileChangedEvent value. */
  @JsonCreator
  public ProfileChangedEvent(
      @JsonProperty("subject") String subject,
      @JsonProperty("previous") ProfileClaims previous,
      @JsonProperty("current") ProfileClaims current,
      @JsonProperty("changedFields") List<String> changedFields) {
    this.subject = subject == null ? "" : subject;
    this.previous = previous;
    this.current = current;
    this.changedFields = changedFields;
  }
}
