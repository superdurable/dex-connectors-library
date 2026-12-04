// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** Page metadata, current version, and converted content. */
public final class Page {
    /** Numeric page ID. */
    public final String id;
    /** Page title. */
    public final String title;
    /** Confluence page status. */
    public final String status;
    /** Numeric space ID. */
    public final String spaceId;
    /** Numeric parent page ID, when present. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String parentPageId;
    /** Page creator, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String authorAccountId;
    /** Page creation time, or the zero timestamp. */
    public final Rfc3339NanoTimestamp createdAt;
    /** Current saved version. */
    public final PageVersion version;
    /** Converted page text. */
    public final String body;
    /** Format of the returned text. */
    public final String bodyFormat;
    /** Whether the body exceeded the output character limit. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isBodyTruncated;
    /** HTTPS address when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String webUrl;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public Page(
            @JsonProperty("id") String id,
            @JsonProperty("title") String title,
            @JsonProperty("status") String status,
            @JsonProperty("spaceId") String spaceId,
            @JsonProperty("parentPageId") String parentPageId,
            @JsonProperty("authorAccountId") String authorAccountId,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("version") PageVersion version,
            @JsonProperty("body") String body,
            @JsonProperty("bodyFormat") String bodyFormat,
            @JsonProperty("isBodyTruncated") boolean isBodyTruncated,
            @JsonProperty("webUrl") String webUrl) {
        this.id = id == null ? "" : id;
        this.title = title == null ? "" : title;
        this.status = status == null ? "" : status;
        this.spaceId = spaceId == null ? "" : spaceId;
        this.parentPageId = parentPageId == null ? "" : parentPageId;
        this.authorAccountId = authorAccountId == null ? "" : authorAccountId;
        this.createdAt = createdAt == null ? Rfc3339NanoTimestamp.ZERO : createdAt;
        this.version = version == null ? new PageVersion(0, null, null, false) : version;
        this.body = body == null ? "" : body;
        this.bodyFormat = bodyFormat == null ? "" : bodyFormat;
        this.isBodyTruncated = isBodyTruncated;
        this.webUrl = webUrl == null ? "" : webUrl;
    }
}
