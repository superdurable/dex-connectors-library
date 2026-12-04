// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.googlecalendar;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

/** One guest in the order returned by Google. */
public final class EventAttendee {
  /** Guest email address. */
  public final String email;
  /** Provider display name. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String displayName;
  /** Google response status. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String responseStatus;
  /** Whether attendance is optional. */
  public final boolean isOptional;
  /** Whether the guest organized the event. */
  public final boolean isOrganizer;
  /** Whether the guest owns the calendar being read. */
  public final boolean isSelf;
  /** Whether the guest is a resource. */
  public final boolean isResource;

  /** Construct the EventAttendee value. */
  @JsonCreator
  public EventAttendee(
      @JsonProperty("email") String email,
      @JsonProperty("displayName") String displayName,
      @JsonProperty("responseStatus") String responseStatus,
      @JsonProperty("isOptional") boolean isOptional,
      @JsonProperty("isOrganizer") boolean isOrganizer,
      @JsonProperty("isSelf") boolean isSelf,
      @JsonProperty("isResource") boolean isResource) {
    this.email = CalendarValues.text(email);
    this.displayName = CalendarValues.text(displayName);
    this.responseStatus = CalendarValues.text(responseStatus);
    this.isOptional = isOptional;
    this.isOrganizer = isOrganizer;
    this.isSelf = isSelf;
    this.isResource = isResource;
  }
}
