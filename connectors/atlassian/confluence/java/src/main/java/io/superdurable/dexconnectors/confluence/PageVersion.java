// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package io.superdurable.dexconnectors.confluence;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;
import io.superdurable.dexconnectors.sdk.Rfc3339NanoTimestamp;

/** The current saved Confluence page version. */
public final class PageVersion {
    /** Version number. */
    public final long number;
    /** Version timestamp, or the zero timestamp. */
    public final Rfc3339NanoTimestamp createdAt;
    /** Author of this version, when supplied. */
    @JsonInclude(JsonInclude.Include.NON_EMPTY)
    public final String authorAccountId;
    /** Whether the version suppressed notifications. */
    @JsonInclude(JsonInclude.Include.NON_DEFAULT)
    public final boolean isMinorEdit;

    /** Construct this value from its wire fields. */
    @JsonCreator
    public PageVersion(
            @JsonProperty("number") long number,
            @JsonProperty("createdAt") Rfc3339NanoTimestamp createdAt,
            @JsonProperty("authorAccountId") String authorAccountId,
            @JsonProperty("isMinorEdit") boolean isMinorEdit) {
        this.number = number;
        this.createdAt = createdAt == null ? Rfc3339NanoTimestamp.ZERO : createdAt;
        this.authorAccountId = authorAccountId == null ? "" : authorAccountId;
        this.isMinorEdit = isMinorEdit;
    }
}
