// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.annotation.*;

/** Bounded identity returned when the member has a verified email. */
@JsonPropertyOrder({
  "subject",
  "name",
  "givenName",
  "familyName",
  "pictureUrl",
  "locale",
  "verifiedEmail"
})
public final class AuthenticatedProfile {
  /** Member identifier. */
  public final String subject;

  /** Full name. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String name;

  /** Given name. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String givenName;

  /** Family name. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String familyName;

  /** HTTPS profile picture. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String pictureUrl;

  /** Member locale. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String locale;

  /** Verified email address. */
  public final String verifiedEmail;

  /** Construct a verified member profile. */
  @JsonCreator
  public AuthenticatedProfile(
      @JsonProperty("subject") String subject,
      @JsonProperty("name") String name,
      @JsonProperty("givenName") String givenName,
      @JsonProperty("familyName") String familyName,
      @JsonProperty("pictureUrl") String pictureUrl,
      @JsonProperty("locale") String locale,
      @JsonProperty("verifiedEmail") String verifiedEmail) {
    this.subject = subject;
    this.name = name;
    this.givenName = givenName;
    this.familyName = familyName;
    this.pictureUrl = pictureUrl;
    this.locale = locale;
    this.verifiedEmail = verifiedEmail;
  }
}
