// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** Metadata for one page matched by CQL. */
public final class PageSummary {
    /** Numeric page ID. */
    public final String id;
    /** Page title. */
    public final String title;
    /** Status when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String status;
    /** Numeric space ID when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spaceId;
    /** Space key when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String spaceKey;
    /** Current version, or zero when unavailable. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final long versionNumber;
    /** Last modification time, or the zero timestamp. */
    public final Rfc3339NanoTimestamp lastModifiedAt;
    /** HTTPS address when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String webUrl;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public PageSummary(
            @JsonProperty("id") String id,
            @JsonProperty("title") String title,
            @JsonProperty("status") String status,
            @JsonProperty("spaceId") String spaceId,
            @JsonProperty("spaceKey") String spaceKey,
            @JsonProperty("versionNumber") long versionNumber,
            @JsonProperty("lastModifiedAt") Rfc3339NanoTimestamp lastModifiedAt,
            @JsonProperty("webUrl") String webUrl) {
        this.id = id == null ? "" : id;
        this.title = title == null ? "" : title;
        this.status = status == null ? "" : status;
        this.spaceId = spaceId == null ? "" : spaceId;
        this.spaceKey = spaceKey == null ? "" : spaceKey;
        this.versionNumber = versionNumber;
        this.lastModifiedAt = lastModifiedAt == null ? Rfc3339NanoTimestamp.ZERO : lastModifiedAt;
        this.webUrl = webUrl == null ? "" : webUrl;
    }
}
