// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** A failure Google reported for one calendar. */
public final class FreeBusyError {
  /** Provider error domain. */
  public final String domain;
  /** Provider error reason. */
  public final String reason;

  /** Construct the FreeBusyError value. */
  @JsonCreator
  public FreeBusyError(
      @JsonProperty("domain") String domain,
      @JsonProperty("reason") String reason) {
    this.domain = CalendarValues.text(domain);
    this.reason = CalendarValues.text(reason);
  }
}
