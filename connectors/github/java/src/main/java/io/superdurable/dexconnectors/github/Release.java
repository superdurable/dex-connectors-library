// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.github;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** Stable release identity and bounded release metadata. */
public final class Release {
    /** Stable provider release ID. */
    public final long id;
    /** Release tag. */
    public final String tagName;
    /** Optional release title. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String name;
    /** Public web URL, when available. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String url;
    /** Bounded release notes. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String body;
    /** Whether release notes were shortened. */
    public final boolean bodyTruncated;
    /** Whether the release is a draft. */
    public final boolean isDraft;
    /** Whether the release is marked as a prerelease. */
    public final boolean isPrerelease;
    /** UTC release creation time. */
    public final Rfc3339NanoTimestamp createdAt;
    /** UTC publication time when present. */
    @JsonInclude(JsonInclude.Include.NON_NULL)
    public final Rfc3339NanoTimestamp publishedAt;

    /** Construct the typed value. */
    @JsonCreator
    public Release(
            @JsonProperty("id") long id,
            @JsonProperty("tagName") String tagName,
            @JsonProperty("name") String name,
            @JsonProperty("url") String url,
            @JsonProperty("body") String body,
            @JsonProperty("bodyTruncated") boolean bodyTruncated,
            @JsonProperty("isDraft") boolean isDraft,
            @JsonProperty("isPrerelease") boolean isPrerelease,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("publishedAt") Rfc3339NanoTimestamp publishedAt) {
        this.id = id;
        this.tagName = tagName == null ? "" : tagName;
        this.name = name == null ? "" : name;
        this.url = url == null ? "" : url;
        this.body = body == null ? "" : body;
        this.bodyTruncated = bodyTruncated;
        this.isDraft = isDraft;
        this.isPrerelease = isPrerelease;
        this.createdAt = createdAt;
        this.publishedAt = publishedAt;
    }
}
