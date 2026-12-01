// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.linkedin;

import com.fasterxml.jackson.annotation.*;

/** Bounded UserInfo claims observed by the profile change Trigger. */
@JsonPropertyOrder({
  "subject",
  "name",
  "givenName",
  "familyName",
  "email",
  "emailVerified",
  "pictureUrl",
  "locale"
})
public final class ProfileClaims {
  /** Member identifier scoped to the LinkedIn application. */
  public final String subject;

  /** Full display name. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String name;

  /** Given name. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String givenName;

  /** Family name. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String familyName;

  /** Canonical email address, including an unverified address. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String email;

  /** Whether the provider verified the email address. */
  public final boolean emailVerified;

  /** Profile picture URL from the most recent observation. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String pictureUrl;

  /** Member locale. */
  @JsonInclude(JsonInclude.Include.NON_EMPTY)
  public final String locale;

  /** Construct the ProfileClaims value. */
  @JsonCreator
  public ProfileClaims(
      @JsonProperty("subject") String subject,
      @JsonProperty("name") String name,
      @JsonProperty("givenName") String givenName,
      @JsonProperty("familyName") String familyName,
      @JsonProperty("email") String email,
      @JsonProperty("emailVerified") boolean emailVerified,
      @JsonProperty("pictureUrl") String pictureUrl,
      @JsonProperty("locale") String locale) {
    this.subject = subject == null ? "" : subject;
    this.name = name == null ? "" : name;
    this.givenName = givenName == null ? "" : givenName;
    this.familyName = familyName == null ? "" : familyName;
    this.email = email == null ? "" : email;
    this.emailVerified = emailVerified;
    this.pictureUrl = pictureUrl == null ? "" : pictureUrl;
    this.locale = locale == null ? "" : locale;
  }
}
