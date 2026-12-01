// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** Conference information attached to the event. */
public final class EventConference {
  /** Google conference solution key. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String solutionType;
  /** Provider conference ID. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String conferenceId;
  /** Video entry point URL. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String joinUrl;
  /** Google conference creation status. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String createRequestStatus;

  /** Construct the EventConference value. */
  @JsonCreator
  public EventConference(
      @JsonProperty("solutionType") String solutionType,
      @JsonProperty("conferenceId") String conferenceId,
      @JsonProperty("joinUrl") String joinUrl,
      @JsonProperty("createRequestStatus") String createRequestStatus) {
    this.solutionType = CalendarValues.text(solutionType);
    this.conferenceId = CalendarValues.text(conferenceId);
    this.joinUrl = CalendarValues.text(joinUrl);
    this.createRequestStatus = CalendarValues.text(createRequestStatus);
  }
}
