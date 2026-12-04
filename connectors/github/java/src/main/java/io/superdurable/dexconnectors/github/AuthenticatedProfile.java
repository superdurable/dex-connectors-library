// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** The authorized GitHub account and its primary verified email. */
public final class AuthenticatedProfile {
    /** Stable GitHub account ID represented as a decimal string. */
    public final String subject;
    /** GitHub account login. */
    public final String login;
    /** Public display name, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;
    /** Primary email address verified by GitHub. */
    public final String verifiedEmail;
    /** HTTP or HTTPS avatar URL, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String avatarUrl;
    /** HTTP or HTTPS account page, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String profileUrl;
    /** Public company name, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String company;
    /** HTTP or HTTPS blog URL, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String blogUrl;
    /** Public location, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String location;
    /** Public biography, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String bio;
    /** Public Twitter username, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String twitterUsername;
    /** Number of public repositories. */
    public final long publicRepos;
    /** Number of followers. */
    public final long followers;
    /** Number of accounts followed. */
    public final long following;
    /** Account creation time in UTC, when available. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp createdAt;
    /** Account update time in UTC, when available. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp updatedAt;

    /** Construct the typed value. */
    @JsonCreator
    public AuthenticatedProfile(
            @JsonProperty("subject") String subject,
            @JsonProperty("login") String login,
            @JsonProperty("name") String name,
            @JsonProperty("verifiedEmail") String verifiedEmail,
            @JsonProperty("avatarUrl") String avatarUrl,
            @JsonProperty("profileUrl") String profileUrl,
            @JsonProperty("company") String company,
            @JsonProperty("blogUrl") String blogUrl,
            @JsonProperty("location") String location,
            @JsonProperty("bio") String bio,
            @JsonProperty("twitterUsername") String twitterUsername,
            @JsonProperty("publicRepos") long publicRepos,
            @JsonProperty("followers") long followers,
            @JsonProperty("following") long following,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("updatedAt") Rfc3339NanoTimestamp updatedAt) {
        this.subject = subject == null ? "" : subject;
        this.login = login == null ? "" : login;
        this.name = name == null ? "" : name;
        this.verifiedEmail = verifiedEmail == null ? "" : verifiedEmail;
        this.avatarUrl = avatarUrl == null ? "" : avatarUrl;
        this.profileUrl = profileUrl == null ? "" : profileUrl;
        this.company = company == null ? "" : company;
        this.blogUrl = blogUrl == null ? "" : blogUrl;
        this.location = location == null ? "" : location;
        this.bio = bio == null ? "" : bio;
        this.twitterUsername = twitterUsername == null ? "" : twitterUsername;
        this.publicRepos = publicRepos;
        this.followers = followers;
        this.following = following;
        this.createdAt = createdAt;
        this.updatedAt = updatedAt;
    }
}
